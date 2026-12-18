# Database (PostgreSQL)
Every table has `id uuid PK default gen_random_uuid()`, `created_at` and `updated_at timestamptz not null default now()`. The app updates `updated_at`. `?` means nullable; everything else is NOT NULL. Money is `numeric(12,2)`, quantity `numeric(12,3)`.
## Tables
| Table | Columns |
|---|---|
| users | phone varchar(15) unique, name text, email text?, role text CHECK farmer/buyer/transporter, state text, district text, locality text, is_active bool default true, deleted_at? |
| farmer_profiles | user_id FK unique, farm_name text? |
| buyer_profiles | user_id FK unique, buyer_type text, business_address text?, gst_number text? |
| otp_codes | phone text, code_hash text, expires_at, attempts int default 0, consumed_at? |
| refresh_tokens | user_id FK, token_hash text unique, expires_at, revoked_at? |
| listings | farmer_id FK users, category text, product text, variety text?, quantity_available CHECK >=0, unit text CHECK kg/quintal/tonne, asking_price CHECK >0, available_from date, harvest_date date?, district text, pickup_address text, description text?, status text default available, deleted_at? |
| listing_images | listing_id FK, url text |
| requirements | buyer_id FK, category, product, variety?, quantity CHECK >0, unit, expected_price?, delivery_district text, needed_by date, transport_preference text, notes?, allow_multiple bool default false, status default open, deleted_at? |
| conversations | farmer_id FK, buyer_id FK, listing_id FK?, requirement_id FK?, CHECK exactly one of the two |
| messages | conversation_id FK, sender_id FK, body text?, image_url?, CHECK one present |
| offers | conversation_id FK, proposed_by FK, parent_offer_id FK?, quantity CHECK >0, unit, price_per_unit CHECK >0, pickup_address, delivery_address, pickup_date, delivery_date, freight_payer CHECK farmer/buyer/shared, farmer_freight_pct int?, status CHECK pending/accepted/rejected/countered/withdrawn/expired, expires_at? |
| orders | buyer_id FK, requirement_id FK?, is_group bool default false, delivery_address |
| order_items | order_id FK, farmer_id FK, offer_id FK unique, listing_id FK?, product, variety?, quantity, unit, price_per_unit, total_amount, pickup_address, status CHECK confirmed/picked_up/delivered/completed/cancelled/not_fulfilled/disputed, cancelled_by FK?, status_reason? |
| shipments | order_item_id FK, transporter_name, transporter_phone, vehicle_number, vehicle_type, capacity_kg, freight_amount, is_active bool default true |
| handovers | shipment_id FK, type CHECK pickup/delivery, otp_hash?, link_token_hash unique, expires_at, attempts int default 0, weight_kg?, photo_url?, verified_at?, confirmed_by_phone?, UNIQUE(shipment_id,type) |
| payments | order_item_id FK unique, amount, status CHECK pending/paid/completed/disputed, reference?, paid_at?, confirmed_at? |
| idempotency_keys | user_id FK, key text, response jsonb, UNIQUE(user_id,key) |
| audit_logs | actor_id FK?, action text, entity text, entity_id uuid |

V2 tables (not in first migration): transporter_profiles, vehicles, load_groups.
## Relationships
User 1–1 profile. Farmer 1–many listings. Listing 1–many images. Conversation 1–many messages and offers. Order 1–many items. Item 1–many shipments (one active), 1–1 payment. Shipment 1–2 handovers. Farmers and buyers are many-to-many through order_items and orders.
## ER diagram
```mermaid
erDiagram
  users ||--o| farmer_profiles : has
  users ||--o| buyer_profiles : has
  users ||--o{ refresh_tokens : has
  users ||--o{ listings : creates
  users ||--o{ requirements : posts
  listings ||--o{ listing_images : has
  listings ||--o{ conversations : about
  requirements ||--o{ conversations : about
  conversations ||--o{ messages : contains
  conversations ||--o{ offers : contains
  users ||--o{ orders : buys
  orders ||--|{ order_items : contains
  offers ||--o| order_items : becomes
  order_items ||--o{ shipments : moves
  shipments ||--o{ handovers : verifies
  order_items ||--|| payments : has
```
`otp_codes`, `idempotency_keys` and `audit_logs` are support tables.
## Indexes
listings(product, district, status); listings(farmer_id); requirements(product, status); messages(conversation_id, created_at); offers(conversation_id, status); orders(buyer_id); order_items(farmer_id, status); otp_codes(phone, created_at).
Partial unique: shipments(order_item_id) WHERE is_active.
## Access rules
Enforced in FastAPI services: users read and change only their own listings, chats and orders. PostgreSQL row-level security can be added later.
## Soft delete
users, listings, requirements. Orders and payments are never deleted.
## Seed data
Farmer Ramesh (+910000000001, Nashik), buyer Priya (+910000000002, Pune), one listing: onion, 500 kg, 25.00 per kg. These are dummy numbers.
## Migration order
users → profiles, otp_codes, refresh_tokens → listings, images, requirements → conversations, messages, offers → orders, order_items → shipments, handovers, payments → idempotency_keys, audit_logs.
