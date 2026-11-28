# Brokerage Developer API & Order Staging Notes (`T0-self`)

- **Authentication Lifecycle:** Your brokerage's developer API uses OAuth 1.0a. Access
  tokens become inactive after 2 hours of inactivity (requires `/oauth/renew_access_token`)
  and expire daily at midnight US Eastern Time.
- **Specific Tax-Lot Order Requirement:** Under the brokerage order-preview API (`PlaceChangedOrder` /
  `PreviewEquityOrder`), specific tax-lot IDs (`lotId` + `quantity`) must be
  explicitly passed in the order payload when executing specific-ID lot
  selection; otherwise the brokerage applies the account's default tax-lot accounting
  method (typically FIFO).
- **Two-Step Execution Flow:** Always call `preview` first (`capabilities: ["read", "compute", "stage"]`)
  to obtain a `previewId` and inspect estimated commission/fees before asking
  the user for the human acknowledgment token required by `irreversible: true`.
