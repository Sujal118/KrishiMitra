# Testing
## Tools
pytest with FastAPI TestClient (unit and API), a real PostgreSQL test database, Vitest and React Testing Library, Playwright (end to end).
## Priority
1. Orders and stock. 2. OTP and permissions. 3. Payments. 4. Listings and chat. 5. UI details.
## Layers
Unit: status rules. Integration: endpoints and database. E2E: register → list → offer → accept → pickup → pay → deliver → confirm.
## Cases
| Feature | Scenario | Input | Expected |
|---|---|---|---|
| Login | Wrong code 5 times | bad code | blocked, 429 |
| Login | Expired code | old code | 410 |
| Listing | Negative quantity | -5 | 422 |
| Listing | Edit another's | other token | 403 |
| Requirement | Farmer creates one | farmer token | 403 |
| Chat | Outsider reads | other token | 403 |
| Offers | Accept own offer | proposer | 403 |
| Orders | Two accepts, stock 500 | 300 + 300 | one succeeds, one 409 |
| Orders | Same Idempotency-Key | repeat | one order |
| Orders | Cancel after pickup | reason | 409 |
| Handover | Delivery first | delivery code | 409 |
| Handover | Reuse code | used code | 409 |
| Payment | Farmer marks paid | farmer token | 403 |
| Payment | Confirm after delivery | farmer | completed |
## Data and mocks
Factory functions with dummy numbers; fresh database state per test; fake SMS, storage and clock. Run concurrency tests with separate connections.
## Targets and commands
80% on services, all critical rules covered. `pytest --cov=app` (needs pytest-cov), `npm test`, `npx playwright test`.
## Manual QA
- [ ] Mobile layout and dark mode
- [ ] Keyboard use
- [ ] Slow or lost network
- [ ] Chat reconnect
- [ ] Full flow on two accounts
Write tests one feature at a time and pass them before continuing.
