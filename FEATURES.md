# Features (MVP)
Build one at a time, tick PLAN.md, and wait for confirmation before the next. Screens follow DESIGN.md. Every screen needs loading, empty and error (retry) states. Validation follows DATABASE.md.

## Login and profile
As a user, I want OTP login, so that I need no password.
- Screens: Login, OTP, Profile
- Data and API: users, profiles, otp_codes, refresh_tokens; /auth/*, /me
- Build order: Migration → OTP service → endpoints → screens
- Edge cases: Expired/wrong code, resend limit, duplicate phone
- Acceptance: 
  - [ ] Main flow works
  - [ ] Edge cases show clear messages
  - [ ] Other users get 403
  - [ ] Tests pass

## Listings and search
As a farmer, I want to list produce; as a buyer, to find it.
- Screens: Home, Listing detail, New listing
- Data and API: listings, listing_images; /listings
- Build order: Model → CRUD → filters → photos → screens
- Edge cases: Negative quantity, bad file, no results, sold out
- Acceptance: 
  - [ ] Main flow works
  - [ ] Edge cases show clear messages
  - [ ] Other users get 403
  - [ ] Tests pass

## Requirements
As a buyer, I want to post a need, so that farmers respond.
- Screens: Requirement list, form, detail
- Data and API: requirements; /requirements
- Build order: Model → endpoints → screens
- Edge cases: Past date, closed requirement
- Acceptance: 
  - [ ] Main flow works
  - [ ] Edge cases show clear messages
  - [ ] Other users get 403
  - [ ] Tests pass

## Chat and offers
As either party, I want to negotiate.
- Screens: Chat list, Chat
- Data and API: conversations, messages, offers; /conversations, /offers, /ws
- Build order: REST history → WebSocket → offers
- Edge cases: Reconnect, expired offer, accepting own offer, unit mismatch
- Acceptance: 
  - [ ] Main flow works
  - [ ] Edge cases show clear messages
  - [ ] Other users get 403
  - [ ] Tests pass

## Orders
As either party, I want agreed terms recorded.
- Screens: Orders list and detail
- Data and API: orders, order_items; /offers/{id}/accept, /orders
- Build order: Locked transaction → screens → cancel/dispute
- Edge cases: Insufficient stock, double tap, cancel after pickup
- Acceptance: 
  - [ ] Main flow works
  - [ ] Edge cases show clear messages
  - [ ] Other users get 403
  - [ ] Tests pass

## Handover
As either party, I want OTP proof of handover.
- Screens: Order detail, Transporter link
- Data and API: shipments, handovers; shipment and handover endpoints
- Build order: Shipment → links → OTP → verify
- Edge cases: Delivery before pickup, used link, poor network, too many attempts
- Acceptance: 
  - [ ] Main flow works
  - [ ] Edge cases show clear messages
  - [ ] Other users get 403
  - [ ] Tests pass

## Payments
As a farmer, I want to confirm receipt.
- Screens: Order detail
- Data and API: payments; /payment/*
- Build order: Status rules → endpoints → buttons
- Edge cases: Missing reference, double confirm, non-payment
- Acceptance: 
  - [ ] Main flow works
  - [ ] Edge cases show clear messages
  - [ ] Other users get 403
  - [ ] Tests pass
