# OWASP API Security Top 10 (2023) — Gym Management SaaS

This is a code-informed working assessment of the Gym Management SaaS API. It records controls visible in the repository and the remaining verification or implementation work. A control marked **implemented** is not a claim of a completed independent security audit.

## Scope and architecture

- Multi-tenant SaaS using a shared PostgreSQL database and shared schema.
- Tenant boundary: `organization_id`; gym-level access is additionally constrained by active organization or gym staff membership.
- API stack: FastAPI, Pydantic, async SQLAlchemy, cookie-based JWT sessions, Redis.
- Main API areas: authentication, organizations, gyms, members, staff, memberships, subscriptions, payments, invoices, and documents.

## Risk-by-risk assessment

| OWASP API Security Top 10 (2023) | Project-specific exposure | Existing controls found | Status / next action |
|---|---|---|---|
| API1: Broken Object Level Authorization (BOLA) | A caller changes `organization_id`, `gym_id`, `member_id`, or subscription/document IDs. | Authenticated user is loaded from the token's user and organization claims; gym-role dependency verifies the gym belongs to that organization and requires active staff membership; member lookup is constrained by gym assignment; organization endpoints compare the path organization ID with the current user's organization. | **Partially addressed.** Added regression tests for cross-organization gym and member-list access. Audit every membership, subscription, payment, invoice, and document lookup for the same tenant constraint. |
| API2: Broken Authentication | Credential attacks, stolen/replayed sessions, weak tokens, account enumeration. | Password hashing, JWT access/refresh cookies, persisted revocable sessions, refresh rotation, email verification, password reset tokens, login/password-reset rate limits, and session revocation are present. | **Controls implemented; verification pending.** Review token algorithm/claims, cookie settings in production, rate-limit storage/atomicity, and abuse tests for every authentication flow. |
| API3: Broken Object Property Level Authorization (BOPLA) | Client submits privileged properties such as `role`, `organization_id`, `is_active`, or ownership fields. | Request schemas define writable fields; member creation explicitly assigns `gym_id` and `organization_id` from trusted server-side context. Pydantic's default extra-field behavior ignores unknown properties. | **Partially addressed.** Added a mass-assignment regression test. Review every create/update schema and consider explicit `extra="forbid"` for security-sensitive request models. |
| API4: Unrestricted Resource Consumption | Expensive list queries, oversized pages, login/reset abuse, large request bodies. | Pagination bounds are present on gym/member list routes; login and password-reset flows have configurable rate limits. | **Partially addressed.** Add general per-IP/user limits, request-body size limits, and endpoint-specific limits for expensive exports/PDF generation. |
| API5: Broken Function Level Authorization (BFLA) | A trainer/receptionist invokes manager/owner actions or an ordinary user invokes staff administration. | Reusable organization- and gym-role dependencies check active staff assignments and allowed roles. | **Partially addressed.** Add a role/endpoint authorization matrix and negative tests for every privileged route; verify new routes always use the correct dependency. |
| API6: Unrestricted Access to Sensitive Business Flows | Abuse of registration, invitations, subscription purchase, payment, refunds, or document generation. | Login/reset/invitation rate-limit settings exist; payment handling has duplicate-payment protection in tests; subscription/payment state transitions are modeled. | **Partially addressed.** Add business-flow throttling, idempotency for provider callbacks and payment creation, and abuse tests for high-value workflows. |
| API7: Server Side Request Forgery (SSRF) | User-controlled URLs cause the server to contact internal services or cloud metadata endpoints. | No evidence in this assessment that arbitrary user-supplied URLs are fetched by the API. Razorpay API base URL is configuration-driven. | **Needs verification.** Keep outbound destinations allowlisted; never fetch arbitrary URLs from request data; validate any future URL-import/webhook features. |
| API8: Security Misconfiguration | Overly broad CORS, missing security headers, exposed docs/debug endpoints, insecure cookies, public internal services. | CORS origins are configurable; production settings require configured origins and secure cookies; cookie SameSite is validated; generic exception handling exists. | **Partially addressed.** Security headers are not yet installed. Review production docs exposure, trusted hosts, TLS termination, Redis/Postgres/Loki/Grafana exposure, and debug settings. |
| API9: Improper Inventory Management | Undocumented, stale, debug, or deprecated API endpoints remain reachable. | FastAPI OpenAPI documentation is available. | **Needs verification.** Maintain an endpoint inventory, API version/deprecation policy, and release checks for undocumented routes. |
| API10: Unsafe Consumption of APIs | Untrusted third-party responses or callbacks are trusted without validation. | Pydantic schemas and explicit application logic are used for inbound API data; Razorpay integration points are configuration-driven. | **Needs verification.** Validate provider signatures, response schemas, timeouts, retry behavior, and never trust client-supplied payment status or provider amounts. |

## First implementation slice

This branch adds regression tests for two concrete boundaries:

1. A user from organization A cannot access or list members from a gym owned by organization B.
2. A member-create request cannot override the route-selected gym or inject privileged properties such as `organization_id`, `role`, or `is_admin`.

These tests protect existing server-side controls; they do not replace the remaining endpoint-by-endpoint audit.

## Completion checklist

- [x] Map the OWASP API Security Top 10 (2023) to the current application.
- [x] Add cross-organization gym access regression tests.
- [x] Add member mass-assignment regression test.
- [ ] Audit all resource lookups in memberships, subscriptions, payments, invoices, and documents for BOLA.
- [ ] Complete the BFLA role/endpoint matrix and negative tests.
- [ ] Add general API resource limits and sensitive-flow abuse controls.
- [ ] Add security headers and production deployment hardening.
- [ ] Add dependency vulnerability scanning with `pip-audit`.
- [ ] Run the full test suite and review CI results before merging.

## Security testing rule

Use at least two distinct organizations in tenant-isolation tests. Testing two gyms belonging to the same organization is useful for gym assignment isolation, but it does not prove organization-level tenant isolation.
