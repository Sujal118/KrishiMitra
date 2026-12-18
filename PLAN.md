# Plan
Each task should take 1–2 hours; split any that grows. Tasks run top to bottom within a phase. V2 starts after launch: group orders → transporter accounts → vehicle verification → load consolidation.

## Phase 1: Foundation
Depends on: —
- [x] **Scaffold FastAPI with /health**. Files: backend/app/main.py. Verify: GET /health returns ok.
- [x] **Scaffold React app**. Files: frontend/src. Verify: Page loads.
- [ ] **Connect PostgreSQL and Alembic**. Files: core/db.py, alembic. Verify: alembic upgrade head works. *(code complete, connection pending)*
- [ ] **Error format and theme tokens**. Files: core/errors.py, styles. Verify: Sample error and theme match docs.
**Definition of Done:** Both apps run locally.

## Phase 2: Auth
Depends on: Foundation
- [ ] **Users and OTP migration**. Files: modules/auth, users. Verify: Tables exist.
- [ ] **OTP request and verify**. Files: modules/auth, integrations/sms. Verify: Console OTP logs in.
- [ ] **Login and profile screens**. Files: features/auth. Verify: Register farmer and buyer.
- [ ] **Refresh, logout, role checks**. Files: core/security.py. Verify: Wrong role gets 403.
**Definition of Done:** Auth tests pass.

## Phase 3: Listings and requirements
Depends on: Auth
- [ ] **Create and view listing end to end**. Files: modules/listings, features/listings. Verify: Buyer sees it.
- [ ] **Search filters and pagination**. Files: listings. Verify: Filters return correct rows.
- [ ] **Photo upload**. Files: integrations/storage. Verify: Image shows.
- [ ] **Requirements end to end**. Files: modules/requirements. Verify: Farmer sees it.
**Definition of Done:** Discovery works on mobile.

## Phase 4: Chat and orders
Depends on: Listings
- [ ] **Conversations and messages**. Files: modules/chat. Verify: Both users see history.
- [ ] **WebSocket push**. Files: modules/chat, hooks. Verify: Message appears live.
- [ ] **Offers and counters**. Files: modules/chat. Verify: Status updates.
- [ ] **Accept offer with row lock and idempotency**. Files: modules/orders. Verify: No oversell or duplicate.
- [ ] **Order screens and cancel**. Files: features/orders. Verify: Cancel restores stock.
**Definition of Done:** Order can be agreed.

## Phase 5: Handover and payment
Depends on: Orders
- [ ] **Transporter details and links**. Files: modules/handovers. Verify: Links created.
- [ ] **OTP, weight and photo**. Files: handovers, public page. Verify: Status changes.
- [ ] **Payment paid/confirm/dispute**. Files: modules/payments. Verify: Item completes.
**Definition of Done:** Full PRD flow works.

## Phase 6: Polish and launch
Depends on: All MVP phases
- [ ] **Security checklist**. Files: AUTH_SECURITY.md. Verify: All items checked.
- [ ] **End-to-end test**. Files: tests. Verify: Passes.
- [ ] **Deploy and demo data**. Files: hosting config. Verify: Live demo works.
**Definition of Done:** README accurate and demo online.
