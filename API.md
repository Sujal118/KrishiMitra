# API
Source: PRD.md, ARCHITECTURE.md, DATABASE.md.
## Rules
- Base `/api/v1`. Breaking changes go to `/api/v2`; adding fields is allowed.
- Headers: `Authorization: Bearer <token>` when auth is required; `Content-Type: application/json` (multipart for uploads).
- Pagination `?page=1&limit=20` (max 100), returns `{"items":[],"page":1,"limit":20,"total":0}`.
- Sorting `?sort=-created_at` or `price`. Filters are query parameters.
- Limits: OTP request 3 per 10 minutes per phone; other calls 100 per minute.
- IDs are UUIDs; examples shorten them.
## Error format
`{"error":{"code":"VALIDATION_ERROR","message":"quantity must be positive","details":[]}}`
All endpoints may also return 429 and 500 (`SERVER_ERROR`).

## Auth (otp_codes, users, refresh_tokens)
### POST /auth/otp/request
Send login OTP. **Auth:** no.
Request: `{"phone":"+910000000001"}`
Success 200: `{"expires_in":300}`
Errors: 422 VALIDATION_ERROR, 429 RATE_LIMITED

### POST /auth/otp/verify
Verify OTP; new users get a signup token. **Auth:** no.
Request: `{"phone":"+910000000001","code":"123456"}`
Success 200: `{"access_token":"jwt","is_new":false} or {"signup_token":"t","is_new":true}`
Errors: 400 BAD_REQUEST, 410 EXPIRED, 422 VALIDATION_ERROR, 429 RATE_LIMITED

### POST /auth/register
Create profile; role cannot be admin. **Auth:** signup token.
Request: `{"signup_token":"t","name":"Ramesh","role":"farmer","state":"Maharashtra","district":"Nashik","locality":"Niphad"}`
Success 201: `{"access_token":"jwt"}`
Errors: 401 UNAUTHORIZED, 409 CONFLICT, 422 VALIDATION_ERROR

### POST /auth/refresh
Rotate refresh cookie. **Auth:** refresh cookie.
Request: `no body`
Success 200: `{"access_token":"jwt"}`
Errors: 401 UNAUTHORIZED

### POST /auth/logout
Revoke refresh token. **Auth:** refresh cookie.
Request: `no body`
Success 204: `empty`
Errors: 401 UNAUTHORIZED

### POST /auth/ws-ticket
Single-use 30s WebSocket ticket. **Auth:** any user.
Request: `no body`
Success 200: `{"ticket":"abc"}`
Errors: 401 UNAUTHORIZED


## Profile
### GET /me
Own profile. **Auth:** any user.
Request: `no body`
Success 200: `{"id":"u1","name":"Ramesh","role":"farmer"}`
Errors: 401 UNAUTHORIZED

### PATCH /me
Edit own profile. **Auth:** any user.
Request: `{"district":"Pune"}`
Success 200: `{"id":"u1","district":"Pune"}`
Errors: 401 UNAUTHORIZED, 422 VALIDATION_ERROR

### DELETE /me
Deactivate account; blocked with open orders. **Auth:** any user.
Request: `no body`
Success 204: `empty`
Errors: 401 UNAUTHORIZED, 409 CONFLICT


## Listings
### GET /listings?product=onion&district=Nashik&min_qty=100&max_price=30
Search (public fields only). **Auth:** any user.
Request: `no body`
Success 200: `{"items":[{"id":"l1","product":"onion","asking_price":"25.00"}],"page":1,"limit":20,"total":1}`
Errors: 401 UNAUTHORIZED, 422 VALIDATION_ERROR

### GET /listings/{id}
Detail without exact address or phone. **Auth:** any user.
Request: `no body`
Success 200: `{"id":"l1","quantity_available":"500","unit":"kg"}`
Errors: 401 UNAUTHORIZED, 404 NOT_FOUND

### POST /listings
Create listing. **Auth:** farmer.
Request: `{"category":"vegetable","product":"onion","quantity_available":500,"unit":"kg","asking_price":25,"available_from":"2027-01-10","district":"Nashik","pickup_address":"Farm road, Niphad"}`
Success 201: `{"id":"l1","status":"available"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 422 VALIDATION_ERROR

### PATCH /listings/{id}
Update own listing. **Auth:** farmer.
Request: `{"quantity_available":300}`
Success 200: `{"id":"l1","quantity_available":"300"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 422 VALIDATION_ERROR

### DELETE /listings/{id}
Soft delete own listing. **Auth:** farmer.
Request: `no body`
Success 204: `empty`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND

### POST /listings/{id}/images
Upload photo (jpg/png, max 5 MB). **Auth:** farmer.
Request: `multipart: file`
Success 201: `{"id":"i1","url":"https://..."}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 413 TOO_LARGE, 415 BAD_FILE_TYPE


## Requirements
### GET /requirements?product=onion
Farmers see open ones; buyers see own. **Auth:** farmer, buyer.
Request: `no body`
Success 200: `{"items":[],"page":1,"limit":20,"total":0}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN

### GET /requirements/{id}
Detail. **Auth:** farmer, owner buyer.
Request: `no body`
Success 200: `{"id":"r1","product":"onion"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND

### POST /requirements
Post a need. **Auth:** buyer.
Request: `{"category":"vegetable","product":"onion","quantity":1000,"unit":"kg","delivery_district":"Pune","needed_by":"2027-01-20","transport_preference":"own"}`
Success 201: `{"id":"r1","status":"open"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 422 VALIDATION_ERROR

### PATCH /requirements/{id}
Edit or close own requirement. **Auth:** buyer.
Request: `{"status":"closed"}`
Success 200: `{"id":"r1","status":"closed"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 422 VALIDATION_ERROR


## Chat and offers
### POST /conversations
Start or reuse a chat about a listing or requirement. **Auth:** farmer, buyer.
Request: `{"listing_id":"l1"}`
Success 201: `{"id":"c1"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 422 VALIDATION_ERROR

### GET /conversations
Own chats. **Auth:** farmer, buyer.
Request: `no body`
Success 200: `{"items":[{"id":"c1"}],"page":1,"limit":20,"total":1}`
Errors: 401 UNAUTHORIZED

### GET /conversations/{id}/messages
History of messages and offers. **Auth:** participant.
Request: `no body`
Success 200: `{"items":[],"page":1,"limit":20,"total":0}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND

### POST /conversations/{id}/messages
Send text or uploaded image. **Auth:** participant.
Request: `{"body":"Can you do 24?"}`
Success 201: `{"id":"m1","body":"Can you do 24?"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 422 VALIDATION_ERROR

### POST /conversations/{id}/images
Upload chat image; then send its URL as image_url. **Auth:** participant.
Request: `multipart: file`
Success 201: `{"url":"https://..."}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 413 TOO_LARGE, 415 BAD_FILE_TYPE

### POST /conversations/{id}/offers
Make or counter an offer. **Auth:** participant.
Request: `{"quantity":200,"unit":"kg","price_per_unit":24,"pickup_address":"Niphad","delivery_address":"Pune market","pickup_date":"2027-01-12","delivery_date":"2027-01-13","freight_payer":"buyer","parent_offer_id":null}`
Success 201: `{"id":"f1","status":"pending"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR

### POST /offers/{id}/accept
Other party accepts; creates order. Header Idempotency-Key required. **Auth:** other participant.
Request: `no body`
Success 201: `{"order_id":"o1","order_item_id":"oi1"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 410 EXPIRED

### POST /offers/{id}/reject
Reject. **Auth:** other participant.
Request: `no body`
Success 200: `{"status":"rejected"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT

### POST /offers/{id}/withdraw
Withdraw own pending offer. **Auth:** proposer.
Request: `no body`
Success 200: `{"status":"withdrawn"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT


## Orders, shipments, payments
### GET /orders
Own orders (farmer sees only own items). **Auth:** farmer, buyer.
Request: `no body`
Success 200: `{"items":[{"id":"o1"}],"page":1,"limit":20,"total":1}`
Errors: 401 UNAUTHORIZED

### GET /orders/{id}
Detail with contacts after confirmation. **Auth:** participant.
Request: `no body`
Success 200: `{"id":"o1","items":[{"id":"oi1","status":"confirmed"}]}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND

### POST /order-items/{id}/cancel
Single order, before pickup only. **Auth:** farmer, buyer of item.
Request: `{"reason":"Vehicle unavailable"}`
Success 200: `{"status":"cancelled"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR

### POST /order-items/{id}/dispute
Raise dispute after pickup. **Auth:** farmer, buyer of item.
Request: `{"reason":"Weight mismatch"}`
Success 200: `{"status":"disputed"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR

### PUT /order-items/{id}/shipment
Add or replace transporter before pickup; returns handover links once. **Auth:** farmer, buyer of item.
Request: `{"transporter_name":"Suresh","transporter_phone":"+910000000003","vehicle_number":"MH14XX1234","vehicle_type":"tempo","capacity_kg":1500,"freight_amount":1200}`
Success 200: `{"id":"s1","pickup_link":"https://...","delivery_link":"https://..."}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR

### POST /handovers/{id}/otp
Generate OTP and show it to the giver. **Auth:** farmer (pickup), buyer (delivery).
Request: `no body`
Success 200: `{"code":"482913","expires_in":600}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 429 RATE_LIMITED

### GET /public/handovers/{token}
Transporter views the task. **Auth:** link token.
Request: `no body`
Success 200: `{"type":"pickup","address":"Niphad"}`
Errors: 404 NOT_FOUND, 410 EXPIRED

### POST /public/handovers/{token}/verify
Submit OTP, weight and photo. **Auth:** link token.
Request: `multipart: code, weight_kg, photo`
Success 200: `{"status":"picked_up"}`
Errors: 400 BAD_REQUEST, 404 NOT_FOUND, 409 CONFLICT, 410 EXPIRED, 413 TOO_LARGE, 415 BAD_FILE_TYPE, 422 VALIDATION_ERROR, 429 RATE_LIMITED

### POST /order-items/{id}/payment/paid
Record payment after pickup, at delivery. **Auth:** buyer.
Request: `{"reference":"UPI123"}`
Success 200: `{"status":"paid"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR

### POST /order-items/{id}/payment/confirm
Confirm receipt; completes a delivered item. **Auth:** farmer.
Request: `no body`
Success 200: `{"status":"completed"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT

### POST /order-items/{id}/payment/dispute
Money not received. **Auth:** farmer.
Request: `{"reason":"Not received"}`
Success 200: `{"status":"disputed"}`
Errors: 401 UNAUTHORIZED, 403 FORBIDDEN, 404 NOT_FOUND, 409 CONFLICT, 422 VALIDATION_ERROR

## WebSocket
`GET /api/v1/ws?ticket=...` sends `{"type":"message","conversation_id":"c1","data":{}}`. Invalid ticket closes with code 1008.
## Flags
idempotency_keys and audit_logs are internal, with no endpoint. V2 features (group orders, transporter accounts, vehicles) have no endpoints yet.
