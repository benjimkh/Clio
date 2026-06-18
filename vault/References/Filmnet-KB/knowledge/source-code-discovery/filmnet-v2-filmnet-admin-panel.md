---
tags:
  - filmnet
  - tech
  - filmnet-kb
categories:
  - teams
  - tech
  - filmnet-kb
aliases:
  - "filmnet-v2-filmnet-admin-panel"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-v2-filmnet-admin-panel.md
source_sha: 9e120bfa741b288ec90f9ad86a42d61f815876de9a85dc6292687aaeef1e44d3
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-v2/filmnet-admin-panel

## Repository

- URL: `https://git.scratnet.com/filmnet-v2/filmnet-admin-panel`
- Local path: `source-repos/filmnet-v2/filmnet-admin-panel`
- Scan status: initial read-only source scan completed
- Scan date: 2026-05-15

## High-Level Classification

`filmnet-admin-panel` is a newer Next.js App Router admin frontend.

The scanned code shows a broad admin surface for identity/RBAC, CMS, assets,
payments, IPO/order workflows, localization, KYC levels, email templates/logs,
and system jobs. Its exact relationship to Anil/Anouk and production FilmNet
OTT operations needs validation.

## Technology

- Next.js App Router
- React 19
- TypeScript
- Tailwind CSS 4
- React Hook Form
- Zod validation
- TanStack Query / TanStack Table
- TipTap rich-text editor
- WebAuthn/passkeys via `@simplewebauthn/browser`
- Google reCAPTCHA v3 integration
- Heroicons and lucide-react
- Standalone Next.js output

## Architecture Observed

Main areas:

- `src/app`: route segments and page entry points
- `src/components/ui`: reusable UI primitives
- `src/components`: business components
- `src/hooks`: feature data-fetching/mutation hooks
- `src/lib/api.ts`: endpoint registry, auth storage, and API client
- `src/lib/validation`: Zod schemas
- `src/lib/i18n`: translation/resource loading
- `src/contexts/AuthContext.tsx`: client-side auth guard and redirects
- `src/types`: shared TypeScript models

## Confirmed Feature Areas From Code

- Admin authentication with password login.
- Admin passkey/WebAuthn login.
- Permission-based navigation and route visibility.
- Users and roles management.
- User compliance/KYC detail workflows.
- KYC levels management.
- CMS pages, posts, media, settings, and cache clearing.
- Asset management, including token/economics-style metadata.
- Payment gateways.
- Payment transactions.
- Manual top-up.
- IPO orders.
- IPO settlement outbox and redrive.
- Email templates and email logs.
- Localization/culture/resource-file management.
- Dashboard stats/config.
- Investor jobs and Hangfire link.
- Profile/passkeys UI.

## API Integration

Primary API base:

- `NEXT_PUBLIC_API_URL`

Fallback in source:

- `https://localhost:3000`

The frontend uses a central `API_ENDPOINTS` registry and `apiClient`.

Representative endpoint groups:

- `/auth/*`
- `/identity/users`
- `/identity/roles`
- `/passkeys/*`
- `/admin/users/*/passkeys`
- `/cms/*`
- `/assets`
- `/agent/security-listings`
- `/admin/email/*`
- `/languages/*`
- `/admin/kyc-levels`
- `/admin/dashboard/*`
- `/admin/investor-jobs`
- `/admin/payments/*`
- `/admin/ipo/*`

## Auth And Session Model

Observed behavior:

- Client-managed bearer-token auth.
- Access token, refresh token, and device id are stored in JS-readable cookies:
  - `filmnet_at`
  - `filmnet_rt`
  - `filmnet_did`
- `Authorization: Bearer <token>` is attached by the frontend API client.
- A single-flight refresh flow retries one time after `401`.
- Missing auth redirects protected routes to `/login`.
- Login supports password and passkey modes.
- Login requests include reCAPTCHA token actions.

## Permissions / Navigation

Navigation is filtered by `usePermissions()` and dot-notation permission keys.

Observed permission domains include:

- `Administration.Users`
- `Administration.Roles`
- `Administration.KycLevels`
- `Payments.Gateways`
- `Payments.Transactions`
- `Payments.Transactions.ManageManual`
- `IPO.Orders`
- `IPO.Orders.SettlementOutbox`
- `Assets`
- `CMS.Pages`
- `CMS.Posts`
- `CMS.Media`
- `CMS.Settings`
- `Email.Templates`
- `Email.Logs`
- `Language`
- `Administration.Hangfire`
- `Administration.InvestorJobs`

## Deployment / Configuration

Important environment variables by name only:

- `NEXT_PUBLIC_API_URL`
- `NEXT_PUBLIC_RECAPTCHA_SITE_KEY`
- `REVALIDATION_SECRET`

Build/run scripts:

- `npm run dev`
- `npm run build`
- `npm run start`
- `npm run lint`

Next.js config uses standalone output and image remote patterns for an S3-like
media host.

## Relationship To Other Systems

Confirmed:

- Consumes an admin/backend API through REST endpoints.
- Uses identity/RBAC endpoints.
- Uses CMS, payment, IPO, localization, email, KYC, and system-job endpoint
  families.

Inferred:

- This is likely a newer admin/backoffice panel separate from legacy Anil and
  newer Anouk.
- Some feature naming suggests non-OTT or investment/asset workflows that need
  product-domain clarification before connecting them to FilmNet VOD operations.

## Production Risk Notes

- Admin bearer tokens are stored in JS-readable cookies by design; XSS exposure
  and CSP controls should be validated.
- The app controls privileged operations: users, roles, payments, manual top-up,
  KYC, CMS publishing, and settlement/outbox redrive.
- Revalidation endpoint uses a secret check only when `REVALIDATION_SECRET` is
  configured; production configuration should enforce this.
- Permission keys in frontend navigation are not a substitute for backend
  authorization.

## Needs Validation

- Whether this is deployed in production, staging, or still under development.
- Relationship to `scrat/anil` and `neptune/anouk`.
- Which backend service owns the API consumed by `NEXT_PUBLIC_API_URL`.
- Whether IPO/assets/token-related features are FilmNet production features,
  internal experiments, or another business domain.
- Release/deployment pipeline and hosting.
- Current admin access policy, SSO/passkey policy, and reCAPTCHA setup.
- Audit logging expectations for manual top-up, KYC changes, role changes, and
  settlement redrive.
