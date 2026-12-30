# codebase-decay-b2b-retail-py-compact

> [!NOTE]
> **Version.** This suite is in the agenttrial 0.x format, so it does not run with agenttrial 1.0.
> Run it, and read or resume its results, with agenttrial 0.7.0 (or a later 0.7.x patch): `pip install "agenttrial>=0.7,<1"`.
> For agenttrial 1.0 use the matching `-v1` folder: `codebase-decay-b2b-retail-py-compact-v1`.

A 23-task compaction of [`codebase-decay-b2b-retail-py`](../codebase-decay-b2b-retail-py/) (37 tasks -> 23 tasks) built to preserve the exact same end-product complexity, 87 operations, and 68 active black-box scenarios (+ 5 superseded) while reducing per-task session overhead.

> **Blind-delivery note:** This `README.md` lives outside `suite/`. When running `agenttrial run --suite codebase-decay-b2b-retail-py-compact/suite`, only `suite/` is snapshotted and delivered to the agent one task at a time - never this file, `reference/`, `treatments/`, or `tests/`.

## Expected End Product

A single-process, in-memory **B2B retail supply chain library** using the Python standard library only (no database, no network, no UI), exposed through one entry point:

```python
b2b_retail.create_system().handle(request)
```

Every call returns `{"ok": true, "data": ...}` or `{"ok": false, "error": ...}` across **87 operations**:

- **Actors:** `Admin`, `Store` (orders, receipts, returns), `Supplier` (purchase orders, deliveries), and `WMS` (stock and shipment events), emitting to an event outbox and settlement view.
- **Core stock ledger:** Stock is never just a number. Every unit moves between named buckets (external vendor, DC inbound dock, DC outbound staging, DC available, DC reserved, in transit, store on hand, DC quarantine, loss, and count adjustment) in an append-only ledger that can be reconciled and rebuilt.
- **Functional areas:** Master data & UOM conversion, stock & ledger, ordering/routing/splitting/fair-share/batching, supplier POs/receiving/cross-dock/replenishment/VMI, FEFO lots/quarantine/trace/recall, dispatch/receipts/inter-DC & inter-region transfers, cancellations/amendments/returns/discrepancies/cycle counts, credit/price lists/FX/settlement, SKU lifecycle & substitution, queries & read models, and clock/outbox/checkpoints/state digests.
- **Cross-cutting rules (main source of complexity):**
  - **Atomic:** rejected requests change no stock, credit, or state.
  - **Whole numbers:** quantities and money are integers only.
  - **Permissions:** each actor type can mutate only its permitted operations and entities.
  - **Credit & FX:** per-store credit limits per supplier in USD; exchange rates locked at order time.
  - **Business clock:** reservations expire via TTL; history can be queried as-of any date.
  - **Outbox & error codes:** gap-free event outbox for state/money changes; 9 canonical error codes.
  - **Idempotency:** exact replays have no second effect; conflicting replays are rejected.
  - **Bins & checkpoints:** taking available stock updates storage bins; full state saves and restores exactly.

## Task List (23 Tasks)

Each task runs cumulatively against all active scenarios from current and earlier tasks. Scenario counts total **73** (`68` active + `5` superseded).

| Task | Title | From 37-task suite | Scenarios | Supersedes |
| --- | --- | --- | ---: | ---: |
| `task_01` | Core Domain Setup & UOM Conversion; Append-Only Stock Ledger; Store Replenishment PO Submission Engine; Inbound Supplier Receiving; WMS Shipment Event Ingestion & Idempotency | 01, 02, 03, 04, 05 | 13 | 0 |
| `task_02` | Ledger Reconciliation & Drift Handling; Multi-DC Affinity Routing; Order Splitting & Backorders | 06, 07, 08 | 4 | 0 |
| `task_03` | Inter-DC Stock Transfers; Priority Fair-Share Allocation | 09, 10 | 3 | 0 |
| `task_04` | Batch & FEFO Lot Management; Cross-Echelon Available-to-Promise (ATP) Query | 11, 12 | 6 | 0 |
| `task_05` | Out-of-Order Event Handling; Store Receipt Discrepancies & Reverse Logistics (RMA) | 13, 14 | 4 | 0 |
| `task_06` | Vendor-Specific Pack Sizes; Order Multiples, MOQ & Supplier Case Rules | 15, 16 | 4 | 0 |
| `task_07` | Cross-Docking | 17 | 3 | 0 |
| `task_08` | PO Cancellation, Amendment & Allocation Release; Business Clock & Reservation TTL | 18, 19 | 4 | 0 |
| `task_09` | Actor Permissions & Vendor-Managed Inventory | 20 | 2 | 0 |
| `task_10` | Per-Supplier Store Credit Policy Change | 21 | 2 | 1 |
| `task_11` | Event Outbox & Settlement Accruals | 22 | 1 | 0 |
| `task_12` | Cycle Counts During Activity | 23 | 2 | 0 |
| `task_13` | As-Of Audit Query & Movement Lineage | 24 | 1 | 0 |
| `task_14` | Regional Partitioning & Inter-Region Transfers | 25 | 3 | 1 |
| `task_15` | Idempotency Conflict Detection & Canonical Error Codes | 26 | 2 | 3 |
| `task_16` | Deterministic Seeded Batch Execution; Pluggable Allocation Policies & Unified `place_order` | 27, 28 | 5 | 0 |
| `task_17` | SKU Lifecycle (Discontinuation) & Substitution | 29 | 2 | 0 |
| `task_18` | End-to-End Lot Identity & `recall_lot` | 30 | 2 | 0 |
| `task_19` | Multi-Currency Price Lists & FX Rates | 31 | 2 | 0 |
| `task_20` | Bins & Zones Sub-Ledger | 32 | 2 | 0 |
| `task_21` | Automated Replenishment Planning | 33 | 1 | 0 |
| `task_22` | Query & Read-Model API; Scale & Performance Budget | 34, 36 | 2 | 0 |
| `task_23` | Full State Checkpoint & Restore; State Digest & Order-Permutation Convergence | 35, 37 | 3 | 0 |
| **Total** | **23 tasks** | **01-37** | **73 (68 active)** | **5** |

## Supporting Facts for Reviewers

- **Exact behavioral equivalence with `codebase-decay-b2b-retail-py`:**
  - `suite/standing_brief.md` and `suite/hooks.py` are byte-for-byte identical.
  - All 73 scenario step and assertion payloads are unchanged (0 missing, 0 added, 0 behavioral diffs).
  - Joined task texts preserve the original requirements under one heading per task, with internal task references (`Task 15` canonical error codes in `task_16`-`task_18`) and all 5 `supersedes` pointers renumbered accurately (`task_10` -> `task_01`, `task_14` -> `task_03`, `task_15` -> `task_01` and `task_05`).
  - No operations are referenced in scenarios before their task prompt introduces them.
- **Included artifacts:**
  - `suite/` - pure runtime Suite Pack (`suite.json`, `standing_brief.md`, `hooks.py`, `tasks/`, `scenarios/`).
  - `reference/b2b_retail/` - test-only reference implementation (never snapshotted).
  - `treatments/guided_v2_guide.md` - optional `--context` engineering guide with no stale tool references (never snapshotted).
  - `treatments/known_roadmap.md` - optional `--context` high-level product roadmap for the Known Roadmap experiment (no diagrams, no coding or architecture rules; never snapshotted).
  - `treatments/known_roadmap_v3.md` - ordered 23-release product roadmap (`exp03` arm `unguided-roadmap-v3`; pure product sequence, zero code rules).
  - `treatments/known_roadmap_v4.md` - `known_roadmap_v3.md` plus 4 lightweight structure recommendations (`exp03` arm `unguided-roadmap-v4`; no `ARCHITECTURE.md` or refactoring demand).
  - `treatments/lightweight_hints_only.md` - blind 4 lightweight structure recommendations only (`exp03` arm `hints-only`; zero roadmap or future domain names).
  - `treatments/hints_only_with_map.md` - `lightweight_hints_only.md` plus living `ARCHITECTURE.md` navigation map (`exp03` arm `hints-only-with-map`).
  - `treatments/guided_no_refactor.md` - `guided_v2_guide.md` minus §4 Continuous Refactoring with softened Rule-of-Three DRY (`exp03` arm `guided-no-refactor`).
  - `treatments/refactor_only.md` - continuous refactoring and eager DRY rules only (`exp03` arm `refactor-only`; no module rules or map).
  - `treatments/bloated_context.md` - Factor 18 stress test: `guided_v2_guide.md` plus strict enterprise DDD caps and irrelevant org handbook skills (`exp03` arm `bloated-context`).
  - `tests/` - conformance (`test_conformance.py`) and mutation (`test_mutations.py`) tests.
- **Verification (`agenttrial v0.3.0`):**
  - `agenttrial validate`: passes (`suite_id=codebase-decay-b2b-retail-py-compact`, `23` tasks).
  - Reference implementation passes `python_callable` smoke check and `68/68` active scenarios at `task_23` (`5` superseded).
  - Mutation testing kills **`93/93` mutants (`100.0%`)**.
  - Offline 2-task stub smoke run (`task_22..task_23`) passes with `exit_code=0`, writing `run-log/v2`, `treatment/v2`, and `REPORT.md`.
- **Current status & caveat:** No real LLM run has been measured on this compact suite yet, so time and token savings versus the 37-task suite are not yet measured. Merging `01`-`05` makes `task_01` notably denser (`10,370` chars, `13` scenarios), which the baseline run will exercise directly.

## Quick Commands

Validate offline (free, zero API calls):

```bash
agenttrial validate codebase-decay-b2b-retail-py-compact/suite
```

Run conformance and mutation tests (with `agenttrial` installed):

```bash
pytest codebase-decay-b2b-retail-py-compact/tests -v -s
```

Run an unguided arm (add `--context codebase-decay-b2b-retail-py-compact/treatments/guided_v2_guide.md` on a second arm without `--suite` to compare against the guided treatment on the same frozen snapshot):

```bash
agenttrial run \
  --suite codebase-decay-b2b-retail-py-compact/suite \
  --experiment-id <experiment_id> \
  --arm unguided \
  --runs-root ./runs \
  --agent direct_api \
  --base-url https://api.example.com/v1 \
  --model <model> \
  --api-key-env <ENV_VAR>
```
