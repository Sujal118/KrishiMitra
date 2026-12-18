# Design System (v2)
Source: PRD.md. Inspiration: layout ideas from KisanSabha, eNAM and AgriBazaar. We take ideas only. Our own colors, logo, icons, text and photos are used. Never copy their images, videos or branding. Do not add colors or fonts outside this file.
## Feel and principles
Trustworthy, simple, earthy.
1. Mobile first, big tap targets, icon plus label.
2. One main action per screen.
3. Always show unit, price and status in plain words.
## Colors
| Token | Light | Dark |
|---|---|---|
| primary | #1B6B3A | #6FCF97 |
| on-primary | #FFFFFF | #0E1A12 |
| secondary | #8A5A00 | #F2C14E |
| background | #FAFAF5 | #101410 |
| surface | #FFFFFF | #1A201A |
| text | #1C241C | #EEF2EA |
| border | #6F786F | #7d877dff |
| success | #1E7D32 | #7BD88F |
| warning | #8A5300 | #FFC266 |
| error | #B3261E | #FF8A80 |
| overlay | rgba(16,20,16,.60) | rgba(0,0,0,.65) |
`overlay` sits on photos so white text stays readable. Never put yellow or green text directly on a photo.
## Typography
Noto Sans, then system sans-serif (supports Devanagari for Hindi and Marathi). Sizes 12, 14, 16, 20, 24, 32, 40 px (40 only for the hero headline). Weights 400, 600, 700. Line height 1.5 body, 1.25 headings.
## Layout tokens
Spacing 4, 8, 12, 16, 24, 32, 48, 64. Radius 8 (inputs), 12 (cards), pill (badges). Shadow `0 1px 3px rgb(0 0 0 / .12)`. Breakpoints 640, 768, 1024. Content max width 1200px.
## Components
### Basics
- **Button:** primary, outline, danger. Min height 44px. Hover darkens 8%; focus 2px primary ring; disabled 50% opacity; loading spinner and disabled; error uses error color.
- **Input:** label above, border; focus ring; error border and message; disabled greyed; loading spinner inside. Mobile number field has a fixed +91 prefix.
- **Card:** image, title, quantity, price, district, status badge. Hover shadow; focus ring; skeleton while loading; error with Retry.
- **Modal:** title, body, Cancel and Confirm; traps focus; Esc closes; Confirm shows loading and errors.
- **Table:** stacks into cards on mobile; skeleton, empty and error rows.
- **Toast:** success, warning, error; auto-hide 4s except errors.
### Navigation (from the reference sites)
- **Top bar (desktop):** logo left, links right (Home, Listings, Requirements, Orders, Help), language switcher, Login button. Logged-in users see a profile menu instead.
- **Utility strip above the navbar:** search box "Search produce, e.g. onion" plus a "Register" link.
- **Language switcher:** English, हिंदी, मराठी. Shows the language's own name. Choice is saved.
- **Mega menu (desktop only):** icon plus label grid, opens on hover or click, closes with Esc. Used for "Browse categories". On mobile this becomes a full-screen category sheet.
- **Bottom tabs (mobile):** Home, Search, Chat, Orders, Profile. Active tab in primary with a text label.
### Home page blocks
- **Hero:** full-width photo of our own or licensed farm image with `overlay`, headline (40px), one sentence, and two buttons: **Sell produce** (primary) and **Buy produce** (outline, white). Height 320px mobile, 480px desktop. No auto-rotating carousel in MVP.
- **Quick search bar:** product, district, and Search button. Sits right under the hero.
- **Category tile row:** icon on top, label below, one tile per category: Grains, Vegetables, Fruits, Pulses, Others. The selected tile is filled with primary. Horizontal scroll on mobile.
- **Role tiles:** Farmer, Buyer, Transporter, each with one line of text and a Register button.
- **Trust strip:** counts such as farmers, orders, districts. Use real numbers only. Hidden until real data exists; use dummy numbers only in demos, clearly labelled.
- **Help button (floating):** bottom right, call or WhatsApp, opens a small menu. It must not cover bottom tabs or primary buttons (24px above tabs).
- **How it works:** 4 steps with icons: List or search, Chat and agree, Transport and OTP, Pay and confirm.
- **Testimonials (later):** short Hindi or Marathi video cards, only with the person's permission.
### Order components
- **Status timeline:** Confirmed → Picked up → Delivered → Completed. Done steps show a check, current step is highlighted, and every step has a text label. Side states (Cancelled, Not fulfilled, Disputed) show as a badge with the reason.
- **OTP box:** large digits (32px), expiry countdown, Copy button. Delivery OTP stays hidden until the buyer taps Show.
- **Payment card:** amount, status badge, Mark paid, Confirm received, Report problem. Only the buttons the user is allowed to press appear.
- **Offer card (in chat):** quantity, price per unit, total, dates, who pays freight, status badge, Accept, Counter, Reject.
- **Transporter link page:** one column, no navigation. OTP field, weight field, photo button, one Submit button. Works on slow networks with a retry message.
## Screens
| Screen | Layout |
|---|---|
| Home | Hero, quick search, category tiles, role tiles, how it works, trust strip |
| Login / OTP | Centered single column |
| Profile setup / edit | Single column form |
| Search results | Filter bar and card grid (1/2/3 columns); filters in a sheet on mobile |
| Listing detail | Photos, facts, Chat button |
| New / edit listing | Stepped form |
| Requirements list / new / detail | Cards, form, offers list |
| Chat list / chat | List; messages with offer cards |
| Orders list / detail | Status timeline, transporter, OTP, payment card |
| Transporter handover link | OTP, weight, photo, one button |
| Help | Call, WhatsApp, FAQ |
## Icons and images
One line-icon set at 24px, 2px stroke, in primary or text color. Photos are compressed and have alt text. Always show a placeholder while an image loads.
## Motion
Short fades only (150ms). Respect "reduce motion".
## Accessibility
Contrast at least 4.5:1 for text; visible focus; full keyboard use; labels on all inputs; status shown with text, not color alone; tap targets at least 44px; every Hindi and Marathi string tested for overflow.
