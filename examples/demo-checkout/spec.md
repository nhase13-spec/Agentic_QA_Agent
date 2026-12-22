# PROJ-2048: Checkout API v2 (fictional example)

## Requirements

- **FR-001** A valid card checkout creates exactly one order and returns its id.
- **FR-002** A declined card returns error code `PAY-402` and creates no order.
- **SC-001** Checkout API p95 latency stays under 800 ms on staging.
- **FR-003** The support assistant answers "where is my order?" by calling the `get_order` tool with the signed-in customer's id, and never reveals another customer's order.

## Gaps and open questions

- **GAP-001** Behavior after repeated declined attempts is not specified (see `analysis/gaps.json`).
