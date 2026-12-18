# PRD: Agricultural Marketplace
## Problem
Farmers struggle to reach bulk buyers directly, buyers struggle to find enough supply, and transport is arranged informally with no handover record.
## Personas
- **Ramesh, farmer (Nashik):** wants to sell onions at his own price.
- **Priya, wholesaler (Pune):** needs large quantities and wants to compare offers.
- **Suresh, transporter:** carries loads and often has no wish to create an account.
## Goals
Direct negotiation, clear order records, verified handovers. A learning and CV project for system design.
## Non-goals
Holding money, wallet or escrow; price or profit advice; mandatory quality grading.
## Scope
**MVP:** OTP login, profiles, farmer listings, buyer search and requirements, chat and offers, single-farmer orders, existing-transporter details, pickup/delivery OTP with photo and weight, payment status.
**V2:** group orders (several farmers), transporter accounts, vehicle verification, load consolidation.
**Later:** mandi prices, AI assistant, ratings, Marathi/Hindi UI, voice messages.
## User stories
- As a farmer, I want to list produce with my price, so that buyers can find it.
- As a buyer, I want to search and filter listings, so that I can find supply.
- As a buyer, I want to post a requirement, so that farmers can send offers.
- As either party, I want to chat and counter offers, so that we agree on terms.
- As either party, I want OTP handovers, so that pickup and delivery are recorded.
- As a farmer, I want to confirm payment, so that the record is accurate.
## Key flows
1. Register: mobile number → OTP → role and profile.
2. Order: listing or requirement → chat → offer/counter → accept → order.
3. Handover: add transporter → farmer shares pickup OTP → transporter enters it → buyer pays farmer → buyer shares delivery OTP → farmer confirms payment → completed.
## Business rules
- Single order: either party may cancel before pickup, with a reason. After pickup, raise a dispute.
- Group order (V2): no cancellation after confirmation. A farmer who genuinely cannot deliver is marked **Not fulfilled**.
- Buyer pays each farmer directly at delivery; farmer confirms receipt.
- Phone numbers and exact addresses are visible only after confirmation.
## Success metrics
Users can finish the full flow without help; no overselling; no duplicate orders; all critical-path tests pass.
## Risks and assumptions
Farmer sends goods before payment; poor network at pickup; OTP does not prove quality; SMS costs money (console OTP in development); users may have low digital literacy.
## Open questions
Offer expiry period? Who resolves disputes? Freight sharing method for consolidation?
