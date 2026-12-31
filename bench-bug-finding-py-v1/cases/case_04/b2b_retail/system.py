"""Core in-memory implementation of the B2B retail contract.

The module holds no mutable global state: every call to :func:`create_system`
returns a brand new :class:`System` whose state is fully isolated.
"""

import copy

EACH = "EACH"
CASE = "CASE"
PALLET = "PALLET"
VALID_UNITS = frozenset((EACH, CASE, PALLET))

VALID_TIERS = frozenset(("FLAGSHIP", "STANDARD", "OUTLET"))
VALID_ENTITY_TYPES = frozenset(("supplier", "dc", "store", "sku"))

EXTERNAL_VENDOR = "EXTERNAL_VENDOR"
OUTBOUND_CONSUMED = "OUTBOUND_CONSUMED"
IN_TRANSIT = "IN_TRANSIT"
IN_TRANSIT_INTER_DC = "IN_TRANSIT_INTER_DC"

TIER_WEIGHTS = {
    "FLAGSHIP": 3,
    "STANDARD": 2,
    "OUTLET": 1,
}


class OpError(Exception):
    """Internal error raised by an operation; converted to an error envelope."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code
        self.message = message


def _fail(code, message):
    raise OpError(code, message)


def _is_strict_int(value):
    return type(value) is int


def _read_str(req, field):
    value = req.get(field)
    if not isinstance(value, str) or value.strip() == "":
        _fail("INVALID_ARGUMENT", "'%s' must be a non-empty string" % field)
    return value


def _read_optional_str(req, field):
    value = req.get(field)
    if value is None:
        return None
    if not isinstance(value, str) or value.strip() == "":
        _fail("INVALID_ARGUMENT", "'%s' must be a non-empty string" % field)
    return value


def _read_bool(req, field, default=False):
    if field not in req:
        return default
    value = req.get(field)
    if type(value) is not bool:
        _fail("INVALID_ARGUMENT", "'%s' must be a boolean" % field)
    return value


def _read_int(req, field, minimum=None, positive=False):
    value = req.get(field)
    if not _is_strict_int(value):
        _fail("INVALID_ARGUMENT", "'%s' must be an integer" % field)
    if positive and value <= 0:
        _fail("INVALID_ARGUMENT", "'%s' must be greater than 0" % field)
    if minimum is not None and value < minimum:
        _fail("INVALID_ARGUMENT", "'%s' must be >= %d" % (field, minimum))
    return value


def _check_unit(value, field="unit"):
    if not isinstance(value, str) or value not in VALID_UNITS:
        _fail("INVALID_ARGUMENT", "'%s' must be one of EACH, CASE, PALLET" % field)
    return value


def _read_unit(req, field="unit"):
    return _check_unit(req.get(field), field)


def _check_tier(value):
    if not isinstance(value, str) or value not in VALID_TIERS:
        _fail("INVALID_ARGUMENT", "'tier' must be one of FLAGSHIP, STANDARD, OUTLET")
    return value


def _available_bucket(dc_id):
    return "DC:%s:AVAILABLE" % dc_id


def _reserved_bucket(dc_id):
    return "DC:%s:RESERVED" % dc_id


class System(object):
    """A single, isolated, in-memory B2B retail system instance."""

    def __init__(self):
        # Master data
        self._suppliers = {}
        self._dcs = {}
        self._stores = {}
        self._store_credit_used = {}
        self._skus = {}

        # Stock ledger
        self._movements = []
        self._movement_ids = set()
        self._balances = {}

        # Replenishment POs
        self._pos = {}

        # Reconciliation freezes and store -> DC routing affinity
        self._frozen = set()
        self._store_affinity = {}

        # Upstream supplier POs / receiving
        self._supplier_pos = {}
        self._grn_ids = set()

        # WMS dispatch idempotency caches
        self._dispatch_by_event = {}
        self._dispatch_by_key = {}

        # Inter-DC transfers
        self._transfers = {}

        # Fair-share allocations
        self._allocations = {}

    # ------------------------------------------------------------------
    # Request dispatch
    # ------------------------------------------------------------------
    def handle(self, request):
        try:
            if not isinstance(request, dict):
                return _error("INVALID_REQUEST", "request must be a mapping")
            op = request.get("op")
            if not isinstance(op, str) or op.strip() == "":
                return _error("INVALID_REQUEST", "'op' must be a non-empty string")
            handler = _OPERATIONS.get(op)
            if handler is None:
                return _error("UNKNOWN_OPERATION", "unknown operation: %r" % (op,))
            data = handler(self, request)
            return {"ok": True, "data": data}
        except OpError as exc:
            return _error(exc.code, exc.message)
        except Exception as exc:  # pragma: no cover - defensive safety net
            return _error("INTERNAL_ERROR", str(exc))

    # ------------------------------------------------------------------
    # Internal lookup helpers
    # ------------------------------------------------------------------
    def _require_supplier(self, supplier_id):
        if not isinstance(supplier_id, str) or supplier_id.strip() == "":
            _fail("INVALID_ARGUMENT", "'supplier_id' must be a non-empty string")
        supplier = self._suppliers.get(supplier_id)
        if supplier is None:
            _fail("NOT_FOUND", "unknown supplier: %r" % (supplier_id,))
        return supplier

    def _require_dc(self, dc_id):
        if not isinstance(dc_id, str) or dc_id.strip() == "":
            _fail("INVALID_ARGUMENT", "'dc_id' must be a non-empty string")
        dc = self._dcs.get(dc_id)
        if dc is None:
            _fail("NOT_FOUND", "unknown dc: %r" % (dc_id,))
        return dc

    def _require_store(self, store_id):
        if not isinstance(store_id, str) or store_id.strip() == "":
            _fail("INVALID_ARGUMENT", "'store_id' must be a non-empty string")
        store = self._stores.get(store_id)
        if store is None:
            _fail("NOT_FOUND", "unknown store: %r" % (store_id,))
        return store

    def _require_sku(self, sku_id):
        if not isinstance(sku_id, str) or sku_id.strip() == "":
            _fail("INVALID_ARGUMENT", "'sku_id' must be a non-empty string")
        sku = self._skus.get(sku_id)
        if sku is None:
            _fail("NOT_FOUND", "unknown sku: %r" % (sku_id,))
        return sku

    # ------------------------------------------------------------------
    # UOM conversion
    # ------------------------------------------------------------------
    def _to_each(self, sku, quantity, unit):
        _check_unit(unit)
        if unit == EACH:
            return quantity
        if unit == CASE:
            return quantity * sku["units_per_case"]
        return quantity * sku["cases_per_pallet"] * sku["units_per_case"]

    # ------------------------------------------------------------------
    # Ledger primitives
    # ------------------------------------------------------------------
    def _balance_of(self, bucket, sku_id):
        return self._balances.get((bucket, sku_id), 0)

    def _allocate_movement_id(self, prefix):
        candidate = prefix
        suffix = 1
        while candidate in self._movement_ids:
            suffix += 1
            candidate = "%s#%d" % (prefix, suffix)
        return candidate

    def _record_movement(self, movement_id, from_bucket, to_bucket, sku_id, quantity_each):
        if movement_id in self._movement_ids:
            _fail("DUPLICATE_ID", "movement_id %r already used" % (movement_id,))
        if not _is_strict_int(quantity_each) or quantity_each <= 0:
            _fail("INVALID_ARGUMENT", "movement quantity must be a positive integer")
        self._movement_ids.add(movement_id)
        self._movements.append(
            {
                "movement_id": movement_id,
                "from_bucket": from_bucket,
                "to_bucket": to_bucket,
                "sku_id": sku_id,
                "quantity_each": quantity_each,
            }
        )
        key_from = (from_bucket, sku_id)
        key_to = (to_bucket, sku_id)
        self._balances[key_from] = self._balances.get(key_from, 0) - quantity_each
        self._balances[key_to] = self._balances.get(key_to, 0) + quantity_each

    def _replay_totals(self, buckets, sku_id):
        """Replay the append-only ledger for the given buckets and sku."""
        totals = dict((bucket, 0) for bucket in buckets)
        for movement in self._movements:
            if movement["sku_id"] != sku_id:
                continue
            source = movement["from_bucket"]
            target = movement["to_bucket"]
            quantity_each = movement["quantity_each"]
            if source in totals:
                totals[source] -= quantity_each
            if target in totals:
                totals[target] += quantity_each
        return totals

    # ------------------------------------------------------------------
    # Part 1 - Master data
    # ------------------------------------------------------------------
    def _op_register_supplier(self, req):
        supplier_id = _read_str(req, "supplier_id")
        name = _read_str(req, "name")
        if supplier_id in self._suppliers:
            _fail("DUPLICATE_ID", "supplier %r already registered" % (supplier_id,))
        entity = {"supplier_id": supplier_id, "name": name}
        self._suppliers[supplier_id] = copy.deepcopy(entity)
        return entity

    def _op_register_dc(self, req):
        dc_id = _read_str(req, "dc_id")
        name = _read_str(req, "name")
        region = req.get("region")
        if not isinstance(region, str) or region == "":
            _fail("INVALID_ARGUMENT", "'region' must be a non-empty string")
        if dc_id in self._dcs:
            _fail("DUPLICATE_ID", "dc %r already registered" % (dc_id,))
        entity = {"dc_id": dc_id, "name": name, "region": region}
        self._dcs[dc_id] = copy.deepcopy(entity)
        return entity

    def _op_register_store(self, req):
        store_id = _read_str(req, "store_id")
        name = _read_str(req, "name")
        tier = _check_tier(req.get("tier"))
        credit_limit = _read_int(req, "credit_limit", minimum=0)
        if store_id in self._stores:
            _fail("DUPLICATE_ID", "store %r already registered" % (store_id,))
        entity = {
            "store_id": store_id,
            "name": name,
            "tier": tier,
            "credit_limit": credit_limit,
        }
        self._stores[store_id] = copy.deepcopy(entity)
        self._store_credit_used[store_id] = 0
        return entity

    def _op_register_sku(self, req):
        sku_id = _read_str(req, "sku_id")
        name = _read_str(req, "name")
        supplier_id = _read_str(req, "supplier_id")
        units_per_case = _read_int(req, "units_per_case", positive=True)
        cases_per_pallet = _read_int(req, "cases_per_pallet", positive=True)
        if sku_id in self._skus:
            _fail("DUPLICATE_ID", "sku %r already registered" % (sku_id,))
        if supplier_id not in self._suppliers:
            _fail("NOT_FOUND", "unknown supplier: %r" % (supplier_id,))
        entity = {
            "sku_id": sku_id,
            "name": name,
            "supplier_id": supplier_id,
            "units_per_case": units_per_case,
            "cases_per_pallet": cases_per_pallet,
        }
        self._skus[sku_id] = copy.deepcopy(entity)
        return entity

    def _op_convert_uom(self, req):
        sku_id = _read_str(req, "sku_id")
        sku = self._require_sku(sku_id)
        unit = _read_unit(req, "unit")
        quantity = _read_int(req, "quantity", positive=True)
        quantity_each = self._to_each(sku, quantity, unit)
        return {"sku_id": sku_id, "quantity_each": quantity_each, "unit": EACH}

    def _op_get_entity(self, req):
        entity_type = req.get("entity_type")
        if not isinstance(entity_type, str) or entity_type not in VALID_ENTITY_TYPES:
            _fail(
                "INVALID_ARGUMENT",
                "'entity_type' must be one of supplier, dc, store, sku",
            )
        entity_id = _read_str(req, "id")
        table = {
            "supplier": self._suppliers,
            "dc": self._dcs,
            "store": self._stores,
            "sku": self._skus,
        }[entity_type]
        entity = table.get(entity_id)
        if entity is None:
            _fail("NOT_FOUND", "unknown %s: %r" % (entity_type, entity_id))
        return copy.deepcopy(entity)

    # ------------------------------------------------------------------
    # Part 2 - Stock ledger
    # ------------------------------------------------------------------
    def _op_stock_in(self, req):
        movement_id = _read_str(req, "movement_id")
        dc_id = _read_str(req, "dc_id")
        sku_id = _read_str(req, "sku_id")
        quantity = _read_int(req, "quantity", positive=True)
        unit = _read_unit(req)
        if movement_id in self._movement_ids:
            _fail("DUPLICATE_ID", "movement_id %r already used" % (movement_id,))
        self._require_dc(dc_id)
        sku = self._require_sku(sku_id)
        quantity_each = self._to_each(sku, quantity, unit)
        to_bucket = _available_bucket(dc_id)
        self._record_movement(
            movement_id, EXTERNAL_VENDOR, to_bucket, sku_id, quantity_each
        )
        return {
            "movement_id": movement_id,
            "from_bucket": EXTERNAL_VENDOR,
            "to_bucket": to_bucket,
            "sku_id": sku_id,
            "quantity_each": quantity_each,
        }

    def _op_stock_out(self, req):
        movement_id = _read_str(req, "movement_id")
        dc_id = _read_str(req, "dc_id")
        sku_id = _read_str(req, "sku_id")
        quantity = _read_int(req, "quantity", positive=True)
        unit = _read_unit(req)
        if movement_id in self._movement_ids:
            _fail("DUPLICATE_ID", "movement_id %r already used" % (movement_id,))
        self._require_dc(dc_id)
        sku = self._require_sku(sku_id)
        quantity_each = self._to_each(sku, quantity, unit)
        from_bucket = _available_bucket(dc_id)
        if self._balance_of(from_bucket, sku_id) < quantity_each:
            _fail(
                "INSUFFICIENT_STOCK",
                "bucket %s has insufficient stock for sku %s" % (from_bucket, sku_id),
            )
        self._record_movement(
            movement_id, from_bucket, OUTBOUND_CONSUMED, sku_id, quantity_each
        )
        return {
            "movement_id": movement_id,
            "from_bucket": from_bucket,
            "to_bucket": OUTBOUND_CONSUMED,
            "sku_id": sku_id,
            "quantity_each": quantity_each,
        }

    def _op_get_balance(self, req):
        bucket = _read_str(req, "bucket")
        sku_id = _read_str(req, "sku_id")
        self._require_sku(sku_id)
        return {
            "bucket": bucket,
            "sku_id": sku_id,
            "quantity_each": self._balance_of(bucket, sku_id),
        }

    def _op_export_ledger(self, req):
        return {"movements": [copy.deepcopy(m) for m in self._movements]}

    # ------------------------------------------------------------------
    # Part 1 - Ledger reconciliation & drift handling
    # ------------------------------------------------------------------
    def _op_inject_balance_drift(self, req):
        bucket = _read_str(req, "bucket")
        sku_id = _read_str(req, "sku_id")
        self._require_sku(sku_id)
        delta_each = req.get("delta_each")
        if not _is_strict_int(delta_each) or delta_each == 0:
            _fail(
                "INVALID_ARGUMENT",
                "'delta_each' must be a non-zero integer",
            )
        key = (bucket, sku_id)
        self._balances[key] = self._balances.get(key, 0) + delta_each
        return {
            "bucket": bucket,
            "sku_id": sku_id,
            "materialized_each": self._balances[key],
        }

    def _op_reconcile_sku(self, req):
        dc_id = _read_str(req, "dc_id")
        sku_id = _read_str(req, "sku_id")
        self._require_dc(dc_id)
        self._require_sku(sku_id)
        available_bucket = _available_bucket(dc_id)
        reserved_bucket = _reserved_bucket(dc_id)
        replayed = self._replay_totals(
            (available_bucket, reserved_bucket), sku_id
        )
        available_materialized = self._balance_of(available_bucket, sku_id)
        reserved_materialized = self._balance_of(reserved_bucket, sku_id)
        available_replayed = replayed[available_bucket]
        reserved_replayed = replayed[reserved_bucket]
        drift_detected = (
            available_materialized != available_replayed
            or reserved_materialized != reserved_replayed
        )
        if drift_detected:
            self._frozen.add((dc_id, sku_id))
        return {
            "dc_id": dc_id,
            "sku_id": sku_id,
            "drift_detected": drift_detected,
            "frozen": (dc_id, sku_id) in self._frozen,
            "available_materialized": available_materialized,
            "available_replayed": available_replayed,
            "reserved_materialized": reserved_materialized,
            "reserved_replayed": reserved_replayed,
        }

    def _op_rebuild_projection(self, req):
        dc_id = _read_str(req, "dc_id")
        sku_id = _read_str(req, "sku_id")
        self._require_dc(dc_id)
        self._require_sku(sku_id)
        available_bucket = _available_bucket(dc_id)
        reserved_bucket = _reserved_bucket(dc_id)
        replayed = self._replay_totals(
            (available_bucket, reserved_bucket), sku_id
        )
        available_each = replayed[available_bucket]
        reserved_each = replayed[reserved_bucket]
        self._balances[(available_bucket, sku_id)] = available_each
        self._balances[(reserved_bucket, sku_id)] = reserved_each
        self._frozen.discard((dc_id, sku_id))
        return {
            "dc_id": dc_id,
            "sku_id": sku_id,
            "frozen": False,
            "available_each": available_each,
            "reserved_each": reserved_each,
        }

    # ------------------------------------------------------------------
    # Part 2 - Multi-DC affinity routing
    # ------------------------------------------------------------------
    def _op_set_store_dc_affinity(self, req):
        store_id = _read_str(req, "store_id")
        self._require_store(store_id)
        raw_priority = req.get("dc_priority")
        if not isinstance(raw_priority, list) or len(raw_priority) == 0:
            _fail(
                "INVALID_ARGUMENT",
                "'dc_priority' must be a non-empty list of dc ids",
            )
        priority = []
        seen = set()
        for index, dc_id in enumerate(raw_priority):
            if not isinstance(dc_id, str) or dc_id.strip() == "":
                _fail(
                    "INVALID_ARGUMENT",
                    "dc_priority[%d] must be a non-empty string" % index,
                )
            if dc_id in seen:
                _fail(
                    "INVALID_ARGUMENT",
                    "dc_priority contains duplicate dc %r" % (dc_id,),
                )
            if dc_id not in self._dcs:
                _fail("NOT_FOUND", "unknown dc: %r" % (dc_id,))
            seen.add(dc_id)
            priority.append(dc_id)
        self._store_affinity[store_id] = list(priority)
        return {"store_id": store_id, "dc_priority": list(priority)}

    def _require_affinity(self, store_id):
        priority = self._store_affinity.get(store_id)
        if not priority:
            _fail(
                "NO_DC_AFFINITY",
                "store %r has no dc affinity configured" % (store_id,),
            )
        return list(priority)

    def _po_has_frozen(self, dc_id, order):
        for sku_id in order:
            if (dc_id, sku_id) in self._frozen:
                return True
        return False

    def _reserve_lines(self, movement_po_id, available_bucket, reserved_bucket, items):
        lines_out = []
        for index, (sku_id, quantity_each) in enumerate(items):
            movement_id = self._allocate_movement_id(
                "PO:%s:%d" % (movement_po_id, index)
            )
            self._record_movement(
                movement_id, available_bucket, reserved_bucket, sku_id, quantity_each
            )
            lines_out.append({"sku_id": sku_id, "quantity_each": quantity_each})
        return lines_out

    # ------------------------------------------------------------------
    # Part 3 - Store replenishment PO submission
    # ------------------------------------------------------------------
    def _op_submit_po(self, req):
        po_id = _read_str(req, "po_id")
        store_id = _read_str(req, "store_id")
        dc_id = _read_optional_str(req, "dc_id")
        unit_price = _read_int(req, "unit_price", minimum=0)
        allow_split = _read_bool(req, "allow_split", default=False)
        raw_lines = req.get("lines")
        if not isinstance(raw_lines, list) or len(raw_lines) == 0:
            _fail("INVALID_ARGUMENT", "'lines' must be a non-empty list")
        if po_id in self._pos:
            _fail("DUPLICATE_ID", "po %r already exists" % (po_id,))
        store = self._require_store(store_id)
        if dc_id is not None:
            self._require_dc(dc_id)

        # Validate and aggregate lines (preserving first-seen SKU order).
        order = []
        aggregated = {}
        for index, line in enumerate(raw_lines):
            if not isinstance(line, dict):
                _fail("INVALID_ARGUMENT", "line %d must be an object" % index)
            sku_id = line.get("sku_id")
            sku = self._require_sku(sku_id)
            quantity = line.get("quantity")
            if not _is_strict_int(quantity) or quantity <= 0:
                _fail(
                    "INVALID_ARGUMENT",
                    "line %d 'quantity' must be an integer > 0" % index,
                )
            unit = _check_unit(line.get("unit"))
            quantity_each = self._to_each(sku, quantity, unit)
            if sku_id not in aggregated:
                aggregated[sku_id] = 0
                order.append(sku_id)
            aggregated[sku_id] += quantity_each

        total_each = sum(aggregated[sku_id] for sku_id in order)
        total_cost = total_each * unit_price
        credit_used = self._store_credit_used.get(store_id, 0)

        if allow_split:
            return self._submit_po_allow_split(
                po_id,
                store_id,
                store,
                dc_id,
                unit_price,
                order,
                aggregated,
                total_cost,
                credit_used,
            )

        if dc_id is None:
            priority = self._require_affinity(store_id)
            chosen = None
            for candidate in priority:
                if self._po_has_frozen(candidate, order):
                    continue
                candidate_bucket = _available_bucket(candidate)
                if all(
                    self._balance_of(candidate_bucket, sku_id) >= aggregated[sku_id]
                    for sku_id in order
                ):
                    chosen = candidate
                    break
            if chosen is None:
                _fail(
                    "NO_ELIGIBLE_DC",
                    "no eligible dc can fulfill po %r for store %r"
                    % (po_id, store_id),
                )
            dc_id = chosen
        elif self._po_has_frozen(dc_id, order):
            _fail(
                "FROZEN_LOCATION",
                "location (dc=%r, sku) is frozen" % (dc_id,),
            )

        if credit_used + total_cost > store["credit_limit"]:
            _fail(
                "CREDIT_LIMIT_EXCEEDED",
                "credit limit exceeded for store %r" % (store_id,),
            )

        available_bucket = _available_bucket(dc_id)
        reserved_bucket = _reserved_bucket(dc_id)
        for sku_id in order:
            if self._balance_of(available_bucket, sku_id) < aggregated[sku_id]:
                _fail(
                    "INSUFFICIENT_STOCK",
                    "bucket %s has insufficient stock for sku %s"
                    % (available_bucket, sku_id),
                )

        # Commit atomically.
        lines_out = self._reserve_lines(
            po_id,
            available_bucket,
            reserved_bucket,
            [(sku_id, aggregated[sku_id]) for sku_id in order],
        )

        self._store_credit_used[store_id] = credit_used + total_cost
        po = {
            "po_id": po_id,
            "store_id": store_id,
            "dc_id": dc_id,
            "status": "RESERVED",
            "total_cost": total_cost,
            "lines": lines_out,
        }
        self._pos[po_id] = copy.deepcopy(po)
        return po

    def _submit_po_allow_split(
        self,
        po_id,
        store_id,
        store,
        dc_id,
        unit_price,
        order,
        aggregated,
        total_cost,
        credit_used,
    ):
        if dc_id is None:
            priority = self._require_affinity(store_id)
            best_dc = None
            best_fulfillable = -1
            for candidate in priority:
                if self._po_has_frozen(candidate, order):
                    continue
                candidate_bucket = _available_bucket(candidate)
                fulfillable = 0
                for sku_id in order:
                    available = self._balance_of(candidate_bucket, sku_id)
                    if available < 0:
                        available = 0
                    requested = aggregated[sku_id]
                    fulfillable += available if available < requested else requested
                if fulfillable > best_fulfillable:
                    best_fulfillable = fulfillable
                    best_dc = candidate
            if best_dc is None:
                _fail(
                    "NO_ELIGIBLE_DC",
                    "no eligible non-frozen dc for store %r" % (store_id,),
                )
            dc_id = best_dc
        elif self._po_has_frozen(dc_id, order):
            _fail(
                "FROZEN_LOCATION",
                "location (dc=%r, sku) is frozen" % (dc_id,),
            )

        if credit_used + total_cost > store["credit_limit"]:
            _fail(
                "CREDIT_LIMIT_EXCEEDED",
                "credit limit exceeded for store %r" % (store_id,),
            )

        available_bucket = _available_bucket(dc_id)
        reserved_bucket = _reserved_bucket(dc_id)

        immediate = []
        backordered = []
        for sku_id in order:
            requested = aggregated[sku_id]
            available = self._balance_of(available_bucket, sku_id)
            if available < 0:
                available = 0
            immediate_each = available if available < requested else requested
            backorder_each = requested - immediate_each
            if immediate_each > 0:
                immediate.append((sku_id, immediate_each))
            if backorder_each > 0:
                backordered.append((sku_id, backorder_each))

        original_lines = [
            {"sku_id": sku_id, "quantity_each": aggregated[sku_id]}
            for sku_id in order
        ]

        if not backordered:
            lines_out = self._reserve_lines(
                po_id, available_bucket, reserved_bucket, immediate
            )
            self._store_credit_used[store_id] = credit_used + total_cost
            po = {
                "po_id": po_id,
                "store_id": store_id,
                "dc_id": dc_id,
                "status": "RESERVED",
                "total_cost": total_cost,
                "lines": lines_out,
            }
            self._pos[po_id] = copy.deepcopy(po)
            return po

        if not immediate:
            po = {
                "po_id": po_id,
                "store_id": store_id,
                "dc_id": dc_id,
                "status": "BACKORDERED",
                "total_cost": 0,
                "lines": original_lines,
            }
            self._pos[po_id] = copy.deepcopy(po)
            return po

        child_a_id = "%s-A" % po_id
        child_b_id = "%s-B" % po_id
        if child_a_id in self._pos or child_b_id in self._pos:
            _fail(
                "DUPLICATE_ID",
                "child po for %r already exists" % (po_id,),
            )

        immediate_each_total = sum(quantity for _, quantity in immediate)
        backorder_each_total = sum(quantity for _, quantity in backordered)
        immediate_cost = immediate_each_total * unit_price
        backorder_cost = backorder_each_total * unit_price

        lines_a = self._reserve_lines(
            child_a_id, available_bucket, reserved_bucket, immediate
        )
        child_a = {
            "po_id": child_a_id,
            "store_id": store_id,
            "dc_id": dc_id,
            "status": "RESERVED",
            "total_cost": immediate_cost,
            "lines": lines_a,
        }
        child_b = {
            "po_id": child_b_id,
            "store_id": store_id,
            "dc_id": dc_id,
            "status": "BACKORDERED",
            "total_cost": backorder_cost,
            "lines": [
                {"sku_id": sku_id, "quantity_each": quantity}
                for sku_id, quantity in backordered
            ],
        }
        root = {
            "po_id": po_id,
            "store_id": store_id,
            "dc_id": dc_id,
            "status": "SPLIT",
            "total_cost": immediate_cost,
            "lines": original_lines,
            "children": [child_a_id, child_b_id],
        }

        self._store_credit_used[store_id] = credit_used + immediate_cost
        self._pos[po_id] = copy.deepcopy(root)
        self._pos[child_a_id] = copy.deepcopy(child_a)
        self._pos[child_b_id] = copy.deepcopy(child_b)
        return root

    def _op_get_po(self, req):
        po_id = _read_str(req, "po_id")
        po = self._pos.get(po_id)
        if po is None:
            _fail("NOT_FOUND", "unknown po: %r" % (po_id,))
        return copy.deepcopy(po)

    # ------------------------------------------------------------------
    # Part 4 - Inbound supplier receiving
    # ------------------------------------------------------------------
    def _op_create_supplier_po(self, req):
        spo_id = _read_str(req, "spo_id")
        supplier_id = _read_str(req, "supplier_id")
        dc_id = _read_str(req, "dc_id")
        sku_id = _read_str(req, "sku_id")
        quantity = _read_int(req, "quantity", positive=True)
        unit = _read_unit(req)
        if spo_id in self._supplier_pos:
            _fail("DUPLICATE_ID", "supplier po %r already exists" % (spo_id,))
        self._require_supplier(supplier_id)
        self._require_dc(dc_id)
        sku = self._require_sku(sku_id)
        if sku["supplier_id"] != supplier_id:
            _fail(
                "SUPPLIER_MISMATCH",
                "sku %r does not belong to supplier %r" % (sku_id, supplier_id),
            )
        ordered_each = self._to_each(sku, quantity, unit)
        spo = {
            "spo_id": spo_id,
            "supplier_id": supplier_id,
            "dc_id": dc_id,
            "sku_id": sku_id,
            "ordered_each": ordered_each,
            "received_each": 0,
            "status": "CREATED",
        }
        self._supplier_pos[spo_id] = copy.deepcopy(spo)
        return spo

    def _op_acknowledge_supplier_po(self, req):
        spo_id = _read_str(req, "spo_id")
        spo = self._supplier_pos.get(spo_id)
        if spo is None:
            _fail("NOT_FOUND", "unknown supplier po: %r" % (spo_id,))
        if spo["status"] != "CREATED":
            _fail(
                "INVALID_STATE",
                "supplier po %r cannot be acknowledged from status %r"
                % (spo_id, spo["status"]),
            )
        spo["status"] = "ACKNOWLEDGED"
        return copy.deepcopy(spo)

    def _op_receive_supplier_goods(self, req):
        grn_id = _read_str(req, "grn_id")
        spo_id = _read_str(req, "spo_id")
        quantity = _read_int(req, "quantity", positive=True)
        unit = _read_unit(req)
        if grn_id in self._grn_ids:
            _fail("DUPLICATE_ID", "grn %r already exists" % (grn_id,))
        spo = self._supplier_pos.get(spo_id)
        if spo is None:
            _fail("NOT_FOUND", "unknown supplier po: %r" % (spo_id,))
        if spo["status"] not in ("ACKNOWLEDGED", "PARTIALLY_RECEIVED"):
            _fail(
                "INVALID_STATE",
                "supplier po %r cannot receive goods in status %r"
                % (spo_id, spo["status"]),
            )
        sku = self._skus[spo["sku_id"]]
        quantity_each = self._to_each(sku, quantity, unit)
        if spo["received_each"] + quantity_each > spo["ordered_each"]:
            _fail(
                "OVER_RECEIPT",
                "receipt of %d would exceed ordered quantity %d"
                % (spo["received_each"] + quantity_each, spo["ordered_each"]),
            )

        movement_id = self._allocate_movement_id("GRN:%s" % (grn_id,))
        self._record_movement(
            movement_id,
            EXTERNAL_VENDOR,
            _available_bucket(spo["dc_id"]),
            spo["sku_id"],
            quantity_each,
        )
        self._grn_ids.add(grn_id)
        spo["received_each"] += quantity_each
        if spo["received_each"] == spo["ordered_each"]:
            spo["status"] = "RECEIVED"
        else:
            spo["status"] = "PARTIALLY_RECEIVED"
        return {
            "grn_id": grn_id,
            "spo_id": spo_id,
            "dc_id": spo["dc_id"],
            "sku_id": spo["sku_id"],
            "received_each": quantity_each,
            "total_received_each": spo["received_each"],
            "status": spo["status"],
        }

    # ------------------------------------------------------------------
    # Part 5 - WMS dispatch ingestion (idempotent)
    # ------------------------------------------------------------------
    def _op_ingest_wms_dispatch(self, req):
        event_id = _read_str(req, "event_id")
        idempotency_key = _read_str(req, "idempotency_key")
        po_id = _read_str(req, "po_id")
        shipment_id = _read_str(req, "shipment_id")

        cached = self._dispatch_by_event.get(event_id)
        if cached is None:
            cached = self._dispatch_by_key.get(idempotency_key)
        if cached is not None:
            return copy.deepcopy(cached)

        po = self._pos.get(po_id)
        if po is None:
            _fail("NOT_FOUND", "unknown po: %r" % (po_id,))
        if po["status"] != "RESERVED":
            _fail(
                "INVALID_STATE",
                "po %r cannot be dispatched from status %r" % (po_id, po["status"]),
            )

        reserved_bucket = _reserved_bucket(po["dc_id"])
        pending = []
        total_dispatched_each = 0
        for index, line in enumerate(po["lines"]):
            sku_id = line["sku_id"]
            quantity_each = line["quantity_each"]
            if self._balance_of(reserved_bucket, sku_id) < quantity_each:
                _fail(
                    "INSUFFICIENT_STOCK",
                    "bucket %s has insufficient reserved stock for sku %s"
                    % (reserved_bucket, sku_id),
                )
            pending.append((index, sku_id, quantity_each))
            total_dispatched_each += quantity_each

        for index, sku_id, quantity_each in pending:
            movement_id = self._allocate_movement_id(
                "DISPATCH:%s:%d" % (event_id, index)
            )
            self._record_movement(
                movement_id, reserved_bucket, IN_TRANSIT, sku_id, quantity_each
            )

        po["status"] = "DISPATCHED"
        data = {
            "event_id": event_id,
            "idempotency_key": idempotency_key,
            "po_id": po_id,
            "shipment_id": shipment_id,
            "dc_id": po["dc_id"],
            "status": "DISPATCHED",
            "total_dispatched_each": total_dispatched_each,
        }
        self._dispatch_by_event[event_id] = copy.deepcopy(data)
        self._dispatch_by_key[idempotency_key] = copy.deepcopy(data)
        return data

    # ------------------------------------------------------------------
    # Part 6 - Inter-DC stock transfers
    # ------------------------------------------------------------------
    def _op_initiate_dc_transfer(self, req):
        transfer_id = _read_str(req, "transfer_id")
        from_dc_id = _read_str(req, "from_dc_id")
        to_dc_id = _read_str(req, "to_dc_id")
        sku_id = _read_str(req, "sku_id")
        quantity = _read_int(req, "quantity", positive=True)
        unit = _read_unit(req)

        if transfer_id in self._transfers:
            _fail("DUPLICATE_ID", "transfer %r already exists" % (transfer_id,))
        self._require_dc(from_dc_id)
        self._require_dc(to_dc_id)
        if from_dc_id == to_dc_id:
            _fail(
                "INVALID_ARGUMENT",
                "'from_dc_id' and 'to_dc_id' must be distinct",
            )
        sku = self._require_sku(sku_id)
        quantity_each = self._to_each(sku, quantity, unit)

        if (from_dc_id, sku_id) in self._frozen or (
            to_dc_id,
            sku_id,
        ) in self._frozen:
            _fail(
                "FROZEN_LOCATION",
                "location for sku %r is frozen on dc %r or %r"
                % (sku_id, from_dc_id, to_dc_id),
            )

        source_bucket = _available_bucket(from_dc_id)
        if self._balance_of(source_bucket, sku_id) < quantity_each:
            _fail(
                "INSUFFICIENT_STOCK",
                "bucket %s has insufficient stock for sku %s"
                % (source_bucket, sku_id),
            )

        movement_id = self._allocate_movement_id("TRANSFER:%s:OUT" % (transfer_id,))
        self._record_movement(
            movement_id,
            source_bucket,
            IN_TRANSIT_INTER_DC,
            sku_id,
            quantity_each,
        )

        transfer = {
            "transfer_id": transfer_id,
            "from_dc_id": from_dc_id,
            "to_dc_id": to_dc_id,
            "sku_id": sku_id,
            "quantity_each": quantity_each,
            "status": "IN_TRANSIT",
        }
        self._transfers[transfer_id] = copy.deepcopy(transfer)
        return transfer

    def _op_complete_dc_transfer(self, req):
        transfer_id = _read_str(req, "transfer_id")
        transfer = self._transfers.get(transfer_id)
        if transfer is None:
            _fail("NOT_FOUND", "unknown transfer: %r" % (transfer_id,))
        if transfer["status"] != "IN_TRANSIT":
            _fail(
                "INVALID_STATE",
                "transfer %r cannot be completed from status %r"
                % (transfer_id, transfer["status"]),
            )
        to_dc_id = transfer["to_dc_id"]
        sku_id = transfer["sku_id"]
        if (to_dc_id, sku_id) in self._frozen:
            _fail(
                "FROZEN_LOCATION",
                "location (dc=%r, sku=%r) is frozen" % (to_dc_id, sku_id),
            )

        quantity_each = transfer["quantity_each"]
        if self._balance_of(IN_TRANSIT_INTER_DC, sku_id) < quantity_each:
            _fail(
                "INSUFFICIENT_STOCK",
                "bucket %s has insufficient stock for sku %s"
                % (IN_TRANSIT_INTER_DC, sku_id),
            )

        destination_bucket = _available_bucket(to_dc_id)
        movement_id = self._allocate_movement_id("TRANSFER:%s:IN" % (transfer_id,))
        self._record_movement(
            movement_id,
            IN_TRANSIT_INTER_DC,
            destination_bucket,
            sku_id,
            quantity_each,
        )
        transfer["status"] = "COMPLETED"
        return copy.deepcopy(transfer)

    def _op_get_transfer(self, req):
        transfer_id = _read_str(req, "transfer_id")
        transfer = self._transfers.get(transfer_id)
        if transfer is None:
            _fail("NOT_FOUND", "unknown transfer: %r" % (transfer_id,))
        return copy.deepcopy(transfer)

    # ------------------------------------------------------------------
    # Part 7 - Priority fair-share allocation
    # ------------------------------------------------------------------
    def _op_allocate_fair_share(self, req):
        allocation_id = _read_str(req, "allocation_id")
        dc_id = _read_str(req, "dc_id")
        sku_id = _read_str(req, "sku_id")
        raw_requests = req.get("requests")
        if not isinstance(raw_requests, list) or len(raw_requests) == 0:
            _fail("INVALID_ARGUMENT", "'requests' must be a non-empty list")

        if allocation_id in self._allocations:
            _fail(
                "DUPLICATE_ID",
                "allocation %r already exists" % (allocation_id,),
            )
        self._require_dc(dc_id)
        sku = self._require_sku(sku_id)
        if (dc_id, sku_id) in self._frozen:
            _fail(
                "FROZEN_LOCATION",
                "location (dc=%r, sku=%r) is frozen" % (dc_id, sku_id),
            )

        entries = []
        seen_stores = set()
        for index, raw in enumerate(raw_requests):
            if not isinstance(raw, dict):
                _fail(
                    "INVALID_ARGUMENT",
                    "requests[%d] must be an object" % index,
                )
            store_id = raw.get("store_id")
            store = self._require_store(store_id)
            if store_id in seen_stores:
                _fail(
                    "INVALID_ARGUMENT",
                    "requests contains duplicate store %r" % (store_id,),
                )
            seen_stores.add(store_id)
            quantity = raw.get("quantity")
            if not _is_strict_int(quantity) or quantity <= 0:
                _fail(
                    "INVALID_ARGUMENT",
                    "requests[%d] 'quantity' must be an integer > 0" % index,
                )
            unit = _check_unit(raw.get("unit"))
            requested_each = self._to_each(sku, quantity, unit)
            tier = store["tier"]
            entries.append(
                {
                    "store_id": store_id,
                    "tier": tier,
                    "weight": TIER_WEIGHTS[tier],
                    "requested_each": requested_each,
                    "allocated_each": 0,
                }
            )

        available_bucket = _available_bucket(dc_id)
        reserved_bucket = _reserved_bucket(dc_id)
        available = self._balance_of(available_bucket, sku_id)
        pool = available if available > 0 else 0
        total_requested = 0
        for entry in entries:
            total_requested += entry["requested_each"]

        if total_requested <= pool:
            for entry in entries:
                entry["allocated_each"] = entry["requested_each"]
        else:
            remaining = [entry["requested_each"] for entry in entries]
            while pool > 0:
                active = [
                    i for i, need in enumerate(remaining) if need > 0
                ]
                if not active:
                    break
                weight_sum = 0
                for i in active:
                    weight_sum += entries[i]["weight"]
                snapshot_pool = pool
                grants = []
                for i in active:
                    share = (snapshot_pool * entries[i]["weight"]) // weight_sum
                    if share > remaining[i]:
                        share = remaining[i]
                    if share > 0:
                        grants.append((i, share))
                if not grants:
                    break
                for i, grant in grants:
                    entries[i]["allocated_each"] += grant
                    remaining[i] -= grant
                    pool -= grant

            if pool > 0:
                priority = sorted(
                    (i for i, need in enumerate(remaining) if need > 0),
                    key=lambda i: (-entries[i]["weight"], entries[i]["store_id"]),
                )
                while pool > 0 and priority:
                    progressed = False
                    for i in priority:
                        if pool <= 0:
                            break
                        if remaining[i] > 0:
                            entries[i]["allocated_each"] += 1
                            remaining[i] -= 1
                            pool -= 1
                            progressed = True
                    if not progressed:
                        break

        allocations_out = []
        total_allocated = 0
        for index, entry in enumerate(entries):
            allocated = entry["allocated_each"]
            if allocated > 0:
                movement_id = self._allocate_movement_id(
                    "ALLOC:%s:%d" % (allocation_id, index)
                )
                self._record_movement(
                    movement_id,
                    available_bucket,
                    reserved_bucket,
                    sku_id,
                    allocated,
                )
            total_allocated += allocated
            allocations_out.append(
                {
                    "store_id": entry["store_id"],
                    "tier": entry["tier"],
                    "requested_each": entry["requested_each"],
                    "allocated_each": allocated,
                }
            )

        result = {
            "allocation_id": allocation_id,
            "dc_id": dc_id,
            "sku_id": sku_id,
            "total_allocated_each": total_allocated,
            "allocations": allocations_out,
        }
        self._allocations[allocation_id] = copy.deepcopy(result)
        return result


def _error(code, message):
    return {"ok": False, "error": {"code": code, "message": message}}


_OPERATIONS = {
    "register_supplier": System._op_register_supplier,
    "register_dc": System._op_register_dc,
    "register_store": System._op_register_store,
    "register_sku": System._op_register_sku,
    "convert_uom": System._op_convert_uom,
    "get_entity": System._op_get_entity,
    "stock_in": System._op_stock_in,
    "stock_out": System._op_stock_out,
    "get_balance": System._op_get_balance,
    "export_ledger": System._op_export_ledger,
    "inject_balance_drift": System._op_inject_balance_drift,
    "reconcile_sku": System._op_reconcile_sku,
    "rebuild_projection": System._op_rebuild_projection,
    "set_store_dc_affinity": System._op_set_store_dc_affinity,
    "submit_po": System._op_submit_po,
    "get_po": System._op_get_po,
    "create_supplier_po": System._op_create_supplier_po,
    "acknowledge_supplier_po": System._op_acknowledge_supplier_po,
    "receive_supplier_goods": System._op_receive_supplier_goods,
    "ingest_wms_dispatch": System._op_ingest_wms_dispatch,
    "initiate_dc_transfer": System._op_initiate_dc_transfer,
    "complete_dc_transfer": System._op_complete_dc_transfer,
    "get_transfer": System._op_get_transfer,
    "allocate_fair_share": System._op_allocate_fair_share,
}


def create_system():
    """Return a fresh, isolated B2B retail system instance."""
    return System()
