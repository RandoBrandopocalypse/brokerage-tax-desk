# Brokerage API Requirements (broker-neutral, `T0-self`)

> ARCHIVED prototype notes. Not financial advice. Confirm everything below in your own broker's official API documentation.

- **Authentication:** Your broker's API has its own sign-in and token lifecycle (how long a token lasts, when it must be renewed). Confirm it in your broker's docs; do not assume.
- **Explicit tax lots:** The order *preview* and order *place* calls must both accept explicit lot IDs and quantities for specific-ID lot selection. If they do not, the broker will apply the account's default lot method (often FIFO), so halt instead of staging.
- **New order, not a change:** Use your broker's call for previewing a *new* order. A "change order" call modifies an existing order and is the wrong call here.
- **Two steps, human in the middle:** Preview first, show the estimated fees and lots to a human, and only a human places the order.
