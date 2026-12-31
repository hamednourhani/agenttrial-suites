Review the package in this case against the spec below. The package is meant to do everything in the three tasks.

## The spec

# Task 01 — Core Domain Setup & UOM Conversion; Append-Only Stock Ledger; Store Replenishment PO Submission Engine; Inbound Supplier Receiving; WMS Shipment Event Ingestion & Idempotency

This task has 5 parts. Implement all of them.

## Part 1: Core Domain Setup & UOM Conversion

Implement master data registration, lookup, and strict integral Unit-of-Measure (UOM) conversion inside `b2b_retail`.

### Required Operations

All operations are invoked via `system.handle(request)`.

#### 1. `register_supplier`
- Request: `{"op": "register_supplier", "supplier_id": str, "name": str}`
- Validation:
  - `supplier_id` and `name` must be non-empty strings (after stripping whitespace).
  - `supplier_id` must be unique (reject duplicates).
- Success `data`: `{"supplier_id": str, "name": str}`

#### 2. `register_dc`
- Request: `{"op": "register_dc", "dc_id": str, "name": str, "region": str}`
- Validation:
  - `dc_id`, `name`, and `region` must be non-empty strings (after stripping whitespace).
  - `dc_id` must be unique (reject duplicates).
- Success `data`: `{"dc_id": str, "name": str, "region": str}`

#### 3. `register_store`
- Request: `{"op": "register_store", "store_id": str, "name": str, "tier": str, "credit_limit": int}`
- Validation:
  - `store_id` and `name` must be non-empty strings (after stripping whitespace).
  - `store_id` must be unique (reject duplicates).
  - `tier` must be one of `"FLAGSHIP"`, `"STANDARD"`, `"OUTLET"`.
  - `credit_limit` must be a strict Python `int` (`type(v) is int`, not `bool`/`float`/`str`) and `>= 0`.
- Success `data`: `{"store_id": str, "name": str, "tier": str, "credit_limit": int}`

#### 4. `register_sku`
- Request: `{"op": "register_sku", "sku_id": str, "name": str, "supplier_id": str, "units_per_case": int, "cases_per_pallet": int}`
- Validation:
  - `sku_id`, `name`, and `supplier_id` must be non-empty strings (after stripping whitespace).
  - `sku_id` must be unique (reject duplicates).
  - `supplier_id` must reference an already-registered supplier.
  - `units_per_case` and `cases_per_pallet` must be strict Python `int` (`type(v) is int`) and `> 0`.
- Success `data`: `{"sku_id": str, "name": str, "supplier_id": str, "units_per_case": int, "cases_per_pallet": int}`

#### 5. `convert_uom`
- Request: `{"op": "convert_uom", "sku_id": str, "quantity": int, "unit": str}`
- Validation:
  - `sku_id` must reference an already-registered SKU.
  - `unit` must be one of `"EACH"`, `"CASE"`, `"PALLET"`.
  - `quantity` must be a strict Python `int` (`type(v) is int`, not `bool`/`float`/`str`) and `> 0`.
- Conversion rules:
  - `"EACH"`: `quantity_each = quantity`
  - `"CASE"`: `quantity_each = quantity * units_per_case`
  - `"PALLET"`: `quantity_each = quantity * cases_per_pallet * units_per_case`
- Success `data`: `{"sku_id": str, "quantity_each": int, "unit": "EACH"}`

#### 6. `get_entity`
- Request: `{"op": "get_entity", "entity_type": str, "id": str}`
- Validation:
  - `entity_type` must be one of `"supplier"`, `"dc"`, `"store"`, `"sku"`.
  - `id` must be a non-empty string referencing an existing entity of that type.
- Success `data`: the exact stored entity dictionary (matching the `data` returned when registered).

## Part 2: Append-Only Stock Ledger

Implement an immutable double-entry stock ledger with stock-in and stock-out movements, balance lookup, and full ledger export.

All ledger quantities are stored strictly in integral `Each` (`type(v) is int`, never `bool`/`float`/`str`). History is append-only (never edit or delete prior movement records).

### Bucket Naming
- External source: `"EXTERNAL_VENDOR"`
- DC available stock: `f"DC:{dc_id}:AVAILABLE"`
- External outbound sink: `"OUTBOUND_CONSUMED"`

### Required Operations

#### 1. `stock_in`
- Request: `{"op": "stock_in", "movement_id": str, "dc_id": str, "sku_id": str, "quantity": int, "unit": str}`
- Business rules:
  - `movement_id` must be a non-empty string unique across all movements.
  - `dc_id` and `sku_id` must be registered; `quantity` must be a strict `int > 0`; `unit` must be `"EACH"`, `"CASE"`, or `"PALLET"`.
  - Records a movement from `"EXTERNAL_VENDOR"` to `f"DC:{dc_id}:AVAILABLE"` for the converted `quantity_each`.
- Success `data`: `{"movement_id": str, "from_bucket": "EXTERNAL_VENDOR", "to_bucket": "DC:<dc_id>:AVAILABLE", "sku_id": str, "quantity_each": int}`

#### 2. `stock_out`
- Request: `{"op": "stock_out", "movement_id": str, "dc_id": str, "sku_id": str, "quantity": int, "unit": str}`
- Business rules:
  - Same `movement_id`, `dc_id`, `sku_id`, `quantity`, and `unit` rules as `stock_in`.
  - `DC:<dc_id>:AVAILABLE` must remain `>= 0` (reject atomically with no movement if stock is insufficient).
  - Records a movement from `f"DC:{dc_id}:AVAILABLE"` to `"OUTBOUND_CONSUMED"`.
- Success `data`: `{"movement_id": str, "from_bucket": "DC:<dc_id>:AVAILABLE", "to_bucket": "OUTBOUND_CONSUMED", "sku_id": str, "quantity_each": int}`

#### 3. `get_balance`
- Request: `{"op": "get_balance", "bucket": str, "sku_id": str}`
- Business rules:
  - `bucket` must be a non-empty string; `sku_id` must be registered.
  - Returns `0` when no movements touch `(bucket, sku_id)`.
- Success `data`: `{"bucket": str, "sku_id": str, "quantity_each": int}`

#### 4. `export_ledger`
- Request: `{"op": "export_ledger"}`
- Success `data`: `{"movements": [{"movement_id": str, "from_bucket": str, "to_bucket": str, "sku_id": str, "quantity_each": int}, ...]}` in append order.

## Part 3: Store Replenishment PO Submission Engine

Implement synchronous store replenishment Purchase Order (PO) submission with cumulative credit checks and atomic single-DC reservation.

### Bucket Naming
- DC reserved stock: `f"DC:{dc_id}:RESERVED"`

### Required Operations

#### 1. `submit_po`
- Request: `{"op": "submit_po", "po_id": str, "store_id": str, "dc_id": str, "unit_price": int, "lines": [{"sku_id": str, "quantity": int, "unit": str}, ...]}`
- Business rules:
  - `po_id` must be a non-empty unique string; `store_id` and `dc_id` must be registered; `unit_price` must be a strict `int >= 0`.
  - `lines` must be a non-empty list; each line must specify a registered `sku_id`, strict `int` `quantity > 0`, and valid `unit` (`"EACH"`, `"CASE"`, `"PALLET"`). Repeated SKUs are aggregated into a single line quantity per `sku_id` (preserving first-seen order).
  - **Credit invariant:** `credit_used + sum(quantity_each) * unit_price <= credit_limit`.
  - **Availability invariant:** `DC:<dc_id>:AVAILABLE >= quantity_each` for every aggregated SKU.
  - **Atomicity:** Any failed validation, credit check, or availability check rejects the entire PO with zero ledger, credit, or PO state changes.
  - On success: move each aggregated SKU's `quantity_each` from `f"DC:{dc_id}:AVAILABLE"` to `f"DC:{dc_id}:RESERVED"` (unique `movement_id` per line), increase store `credit_used` by `total_cost`, and store the PO with `status="RESERVED"`.
- Success `data`: `{"po_id": str, "store_id": str, "dc_id": str, "status": "RESERVED", "total_cost": int, "lines": [{"sku_id": str, "quantity_each": int}, ...]}`

#### 2. `get_po`
- Request: `{"op": "get_po", "po_id": str}`
- Business rules: `po_id` must exist.
- Success `data`: stored PO dictionary matching `submit_po`'s `data` format.

## Part 4: Inbound Supplier Receiving

Implement upstream supplier Purchase Orders (EDI 855 acknowledgment) and DC dock receiving (Goods-Received Notes) crediting `DC:<dc_id>:AVAILABLE` from `EXTERNAL_VENDOR`.

### Required Operations

#### 1. `create_supplier_po`
- Request: `{"op": "create_supplier_po", "spo_id": str, "supplier_id": str, "dc_id": str, "sku_id": str, "quantity": int, "unit": str}`
- Business rules:
  - `spo_id` must be a non-empty unique string; `supplier_id`, `dc_id`, and `sku_id` must be registered.
  - `supplier_id` must match the SKU's registered supplier.
  - `quantity` must be a strict `int > 0` and `unit` valid (`"EACH"`, `"CASE"`, `"PALLET"`).
- Success `data`: `{"spo_id": str, "supplier_id": str, "dc_id": str, "sku_id": str, "ordered_each": int, "received_each": 0, "status": "CREATED"}`

#### 2. `acknowledge_supplier_po`
- Request: `{"op": "acknowledge_supplier_po", "spo_id": str}`
- Business rules:
  - `spo_id` must exist with `status == "CREATED"`; transitions status to `"ACKNOWLEDGED"`.
- Success `data`: updated supplier PO dictionary (`status="ACKNOWLEDGED"`).

#### 3. `receive_supplier_goods`
- Request: `{"op": "receive_supplier_goods", "grn_id": str, "spo_id": str, "quantity": int, "unit": str}`
- Business rules:
  - `grn_id` must be a non-empty unique string; `spo_id` must exist with `status` in `{"ACKNOWLEDGED", "PARTIALLY_RECEIVED"}`.
  - `quantity` must be a strict `int > 0` and `unit` valid.
  - **Over-receipt invariant:** `received_each + quantity_each <= ordered_each` (reject atomically with zero ledger or state changes otherwise).
  - On success: move `quantity_each` from `"EXTERNAL_VENDOR"` to `f"DC:{dc_id}:AVAILABLE"`, increment `received_each`, and set `status` to `"RECEIVED"` when fully received or `"PARTIALLY_RECEIVED"` otherwise.
- Success `data`: `{"grn_id": str, "spo_id": str, "dc_id": str, "sku_id": str, "received_each": int, "total_received_each": int, "status": str}`

## Part 5: WMS Shipment Event Ingestion & Idempotency

Implement idempotent ingestion of WMS dispatch notifications that move reserved DC stock to `IN_TRANSIT`.

### Bucket Naming
- In-transit bucket: `"IN_TRANSIT"`

### Required Operations

#### 1. `ingest_wms_dispatch`
- Request: `{"op": "ingest_wms_dispatch", "event_id": str, "idempotency_key": str, "po_id": str, "shipment_id": str}`
- Business rules:
  - `event_id`, `idempotency_key`, `po_id`, and `shipment_id` must be non-empty strings.
  - **Idempotency invariant:** If `event_id` or `idempotency_key` matches a previously succeeded dispatch event, return that exact original success response with zero additional ledger or state effects. Failed calls are never cached.
  - For new events, `po_id` must exist with `status == "RESERVED"`.
  - On success: move each PO line's `quantity_each` from `f"DC:{po.dc_id}:RESERVED"` to `"IN_TRANSIT"`, transition PO status to `"DISPATCHED"`, and remember the response under both `event_id` and `idempotency_key`.
- Success `data`: `{"event_id": str, "idempotency_key": str, "po_id": str, "shipment_id": str, "dc_id": str, "status": "DISPATCHED", "total_dispatched_each": int}`

# Task 02 — Ledger Reconciliation & Drift Handling; Multi-DC Affinity Routing; Order Splitting & Backorders

This task has 3 parts. Implement all of them.

## Part 1: Ledger Reconciliation & Drift Handling

Implement balance drift simulation, reconciliation detection with automatic SKU-location freeze, and projection rebuild from the append-only ledger.

### Required Operations

#### 1. `inject_balance_drift`
- Request: `{"op": "inject_balance_drift", "bucket": str, "sku_id": str, "delta_each": int}`
- Business rules:
  - `bucket` must be a non-empty string; `sku_id` must be registered.
  - `delta_each` must be a non-zero strict `int` (`type(v) is int`, positive or negative).
  - Adjusts only the materialized balance for `(bucket, sku_id)` by `delta_each` without appending any ledger movement.
- Success `data`: `{"bucket": str, "sku_id": str, "materialized_each": int}`

#### 2. `reconcile_sku`
- Request: `{"op": "reconcile_sku", "dc_id": str, "sku_id": str}`
- Business rules:
  - `dc_id` and `sku_id` must be registered.
  - Compares replayed ledger totals against materialized balances for `f"DC:{dc_id}:AVAILABLE"` and `f"DC:{dc_id}:RESERVED"`.
  - If either diverges, `(dc_id, sku_id)` becomes frozen; while frozen, `submit_po` requests touching `(dc_id, sku_id)` are rejected atomically with no ledger or credit effect.
- Success `data`: `{"dc_id": str, "sku_id": str, "drift_detected": bool, "frozen": bool, "available_materialized": int, "available_replayed": int, "reserved_materialized": int, "reserved_replayed": int}`

#### 3. `rebuild_projection`
- Request: `{"op": "rebuild_projection", "dc_id": str, "sku_id": str}`
- Business rules:
  - `dc_id` and `sku_id` must be registered.
  - Restores materialized balances for `f"DC:{dc_id}:AVAILABLE"` and `f"DC:{dc_id}:RESERVED"` from the append-only ledger and lifts any freeze on `(dc_id, sku_id)`.
- Success `data`: `{"dc_id": str, "sku_id": str, "frozen": False, "available_each": int, "reserved_each": int}`

## Part 2: Multi-DC Affinity Routing

Add store-to-DC affinity priority lists so `submit_po` can automatically select the first eligible non-frozen DC when `dc_id` is omitted.

### Required Operations

#### 1. `set_store_dc_affinity`
- Request: `{"op": "set_store_dc_affinity", "store_id": str, "dc_priority": [str, ...]}`
- Business rules:
  - `store_id` must be registered.
  - `dc_priority` must be a non-empty list of unique, registered `dc_id` strings.
  - Replaces any prior priority list for that store.
- Success `data`: `{"store_id": str, "dc_priority": [str, ...]}`

#### 2. Update `submit_po`
- Business rules:
  - `dc_id` is now optional. When provided, existing single-DC rules apply unchanged.
  - When `dc_id` is omitted or `None`, the store must have an affinity list configured. Select the first DC in `dc_priority` order where no PO SKU is frozen and every aggregated SKU can be fulfilled in full from `DC:<dc_id>:AVAILABLE`.
  - If no eligible DC exists, reject atomically with zero ledger or credit effects. On success, reserve all lines at the chosen DC and return its `dc_id`.

## Part 3: Order Splitting & Backorders

Extend `submit_po` with an optional `allow_split: bool` flag (default `False`) so partially available orders split deterministically into an immediate reservation child PO and a backorder child PO.

### Updates to `submit_po`
- Optional request field: `"allow_split": bool` (must be strict `bool` if provided; default `False`).
- Business rules:
  - When `allow_split` is `False` or omitted, existing all-or-nothing behavior applies unchanged.
  - When `allow_split` is `True`:
    - If `dc_id` is omitted or `None`, choose the non-frozen DC in `dc_priority` that can immediately fulfill the largest total `Each` across the aggregated PO lines (tie-breaking by `dc_priority` order); reject if no eligible non-frozen DC exists.
    - Reject atomically if any PO SKU is frozen at the chosen DC or if `credit_used + sum(requested_each) * unit_price > credit_limit` (full-order credit check).
    - Per aggregated SKU (first-seen order), immediately reservable stock is `min(max(0, available_each), requested_each)` and the shortfall is backordered.
    - **Full availability (no backorder):** single PO with `status="RESERVED"`, reserving all stock and charging `full_cost`.
    - **Partial availability (both immediate and backordered > 0):** create child `f"{po_id}-A"` (`status="RESERVED"`, immediate SKUs, reserves stock, charges immediate cost) and child `f"{po_id}-B"` (`status="BACKORDERED"`, backordered SKUs, `total_cost = backorder_each * unit_price`, zero ledger movement and zero credit charged); store root `po_id` with `status="SPLIT"`, `children=[f"{po_id}-A", f"{po_id}-B"]`, `total_cost = immediate_cost`, and the original aggregated `lines`.
    - **Zero availability (all backordered):** single PO with `status="BACKORDERED"`, `total_cost=0`, original aggregated `lines`, zero ledger movement and zero credit charged.
  - Root and child POs must all be retrievable via `get_po`, and `ingest_wms_dispatch` must work on `RESERVED` child POs.

# Task 03 — Inter-DC Stock Transfers; Priority Fair-Share Allocation

This task has 2 parts. Implement all of them.

## Part 1: Inter-DC Stock Transfers

Implement stock rebalancing transfers between two distinct regional DCs using an explicit `IN_TRANSIT_INTER_DC` bucket.

### Bucket Naming
- Inter-DC transit bucket: `"IN_TRANSIT_INTER_DC"`

### Required Operations

#### 1. `initiate_dc_transfer`
- Request: `{"op": "initiate_dc_transfer", "transfer_id": str, "from_dc_id": str, "to_dc_id": str, "sku_id": str, "quantity": int, "unit": str}`
- Business rules:
  - `transfer_id` must be a non-empty unique string; `from_dc_id` and `to_dc_id` must be registered and distinct; `sku_id` registered; `quantity` strict `int > 0`; `unit` valid.
  - Neither `(from_dc_id, sku_id)` nor `(to_dc_id, sku_id)` may be frozen; `DC:<from_dc_id>:AVAILABLE` must cover `quantity_each`.
  - On success: move `quantity_each` from `f"DC:{from_dc_id}:AVAILABLE"` to `"IN_TRANSIT_INTER_DC"` and store the transfer with `status="IN_TRANSIT"`.
- Success `data`: `{"transfer_id": str, "from_dc_id": str, "to_dc_id": str, "sku_id": str, "quantity_each": int, "status": "IN_TRANSIT"}`

#### 2. `complete_dc_transfer`
- Request: `{"op": "complete_dc_transfer", "transfer_id": str}`
- Business rules:
  - `transfer_id` must exist with `status == "IN_TRANSIT"` (reject duplicate completion); `(to_dc_id, sku_id)` must not be frozen.
  - On success: move `quantity_each` from `"IN_TRANSIT_INTER_DC"` to `f"DC:{to_dc_id}:AVAILABLE"` and set `status="COMPLETED"`.
- Success `data`: updated transfer dictionary (`status="COMPLETED"`).

#### 3. `get_transfer`
- Request: `{"op": "get_transfer", "transfer_id": str}`
- Business rules: `transfer_id` must exist.
- Success `data`: stored transfer dictionary.

## Part 2: Priority Fair-Share Allocation

Implement deterministic tier-based fair-share rationing when multiple stores compete for limited stock of a SKU at a DC.

### Tier Weights
- `"FLAGSHIP"`: `3`
- `"STANDARD"`: `2`
- `"OUTLET"`: `1`

### Required Operations

#### 1. `allocate_fair_share`
- Request: `{"op": "allocate_fair_share", "allocation_id": str, "dc_id": str, "sku_id": str, "requests": [{"store_id": str, "quantity": int, "unit": str}, ...]}`
- Business rules:
  - `allocation_id` must be a non-empty unique string; `dc_id` and `sku_id` must be registered; `(dc_id, sku_id)` must not be frozen.
  - `requests` must be a non-empty list with unique registered `store_id`s, strict `int` `quantity > 0`, and valid `unit`.
  - **Allocation contract (integral `Each` only):**
    - When total requested `<=` available `DC:<dc_id>:AVAILABLE`, grant every store its full request.
    - When scarce, allocate iteratively in whole `Each` proportional to tier weights across currently unsatisfied stores (taking the integer floor `(remaining_pool * weight) // active_weight_sum`, capped at each store's remaining need) until no unsatisfied store receives a whole weighted unit.
    - Distribute any leftover single `Each` one at a time to unsatisfied stores ordered by `(-tier_weight, store_id)` until the pool is exhausted or all requests are filled.
  - On success: for each store with `allocated_each > 0` (in input order), move `allocated_each` from `f"DC:{dc_id}:AVAILABLE"` to `f"DC:{dc_id}:RESERVED"`.
- Success `data`: `{"allocation_id": str, "dc_id": str, "sku_id": str, "total_allocated_each": int, "allocations": [{"store_id": str, "tier": str, "requested_each": int, "allocated_each": int}, ...]}` (preserving input order).

## Scenarios the program will be run against (ids only)

- task_01:happy_path_registration_and_lookup
- task_01:uom_conversions_integral
- task_01:reject_duplicates_and_empty_strings
- task_01:reject_unknown_refs_and_invalid_enums
- task_01:reject_non_integral_and_invalid_quantities
- task_01:instance_isolation
- task_01:stock_in_out_balance_and_export
- task_01:reject_negative_duplicate_and_invalid_movements
- task_01:po_reserves_stock_and_consumes_credit
- task_01:po_atomic_rollback_and_repeated_sku_aggregation
- task_01:global_credit_limit_shared_across_suppliers
- task_01:supplier_po_ack_partial_and_full_receipt
- task_01:wms_dispatch_and_idempotent_replays
- task_02:detect_drift_freeze_reject_po_and_rebuild
- task_02:drift_without_rebuild_leaves_ledger_intact
- task_02:affinity_routes_to_fallback_and_skips_frozen
- task_02:split_po_partial_full_and_zero_stock
- task_03:inter_dc_transfer_lifecycle_and_conservation
- task_03:fair_share_scarce_pool_with_remainder
- task_03:fair_share_caps_and_lexicographical_tiebreak
