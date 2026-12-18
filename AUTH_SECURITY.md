# Auth and Security
Login is **mobile OTP only**: no email/password, OAuth or magic link in MVP, so there is no password reset. Lost number recovery needs manual support.
## Flows
- Signup: request OTP → verify → signup token (10 min) → profile and role.
- Login: request OTP → verify → tokens.
- Logout: revoke refresh token and clear cookie.
## Tokens
- Access JWT: 15 minutes, kept in memory (limits theft from storage).
- Refresh token: random, 7 days, HttpOnly Secure SameSite=Lax cookie, stored hashed, rotated on use. Reuse revokes all sessions.
- In production, proxy `/api` through the frontend domain so the cookie is same-site.
## OTP
Login: 6 digits, 5 minutes. Handover: 10 minutes. 5 attempts, single use, HMAC hash with OTP_SECRET, resend limits. Pickup and delivery codes differ.
Handover links use long random tokens, stored hashed, expiring after 7 days.
## Permissions
| Action | Farmer | Buyer | Link holder |
|---|---|---|---|
| Manage listings | own | no | no |
| Manage requirements | view open | own | no |
| Chat, offers, orders | own | own | no |
| Mark paid | no | own | no |
| Confirm payment | own | no | no |
| Verify handover | no | no | that task |
## Protection
- Rate limits: stop guessing and SMS abuse.
- CORS allowlist: only our frontend.
- CSRF: SameSite plus Origin check on cookie endpoints.
- XSS: React escaping; never use raw HTML.
- Pydantic validation; ORM queries prevent SQL injection.
- Uploads: check type, content and size.
- HTTPS everywhere; secrets only in environment variables, never in Git.
## Privacy
Collect minimum data, no Aadhaar or bank details, hide phone and address until confirmation, explain data use, allow correction and deletion. Review DPDP obligations before real users.
## Launch checklist
- [ ] Ownership tests
- [ ] OTP limits
- [ ] No secrets or OTPs in logs
- [ ] Real SMS provider (console disabled)
- [ ] HTTPS and CORS
- [ ] Database backup tested
- [ ] Dependency audit
