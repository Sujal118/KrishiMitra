# Integrations
All calls go through `backend/app/integrations/`, never from the frontend.
## SMS (login OTP and transporter links)
MSG91 or Twilio. Env: SMS_PROVIDER, SMS_API_KEY. Use HTTPS with httpx. Setup: account → sender and DLT template registration for India → key → test. Local: `console`. Retry network errors at most twice; a retry may send a duplicate, so reuse the same code. Fallback: show "try again"; a user can copy a handover link and share it. Costs per message; rate-limit.
## File storage
Cloudinary. Env: CLOUDINARY_URL. Package: `cloudinary`. Setup: account → URL → test folder. Validate before upload; use authenticated delivery for sensitive files. Retry once; if down, fail the upload clearly and keep form data. Handover needs a photo, so the user retries. Check free-tier limits.
## Payments
No gateway. Users pay directly by UPI or bank; the app records status. No webhooks. A regulated gateway needs a separate design.
## Email
Not needed in MVP.
## Later
- Mandi prices: data.gov.in / AGMARKNET; verify access, terms and limits; cache and show date.
- AI assistant: LLM API; answer from platform data; no price or profit advice.
- Vehicle verification: authorised VAHAN access or a compliant provider; manual review as fallback.
## Idempotency and webhooks
Offer acceptance uses Idempotency-Key. If a webhook is added, verify its signature and ignore repeated event IDs.
## Testing
Fake each integration in tests; use provider test credentials for manual checks.
