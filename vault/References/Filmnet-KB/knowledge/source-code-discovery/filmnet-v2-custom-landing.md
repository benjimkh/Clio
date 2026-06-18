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
  - "filmnet-v2-custom-landing"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-v2-custom-landing.md
source_sha: 3bb66043422a2b7d1234703967b87cae5e6975d726fffe4030b23c14ed834555
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-v2/custom-landing

## Repository

- URL: `https://git.scratnet.com/filmnet-v2/custom-landing`
- Local path: `source-repos/filmnet-v2/custom-landing`
- Scan status: initial read-only source scan completed
- Scan date: 2026-05-15

## High-Level Classification

`custom-landing` is a small Next.js campaign landing frontend for a FilmNet
festival/registration flow. The visible assets and text indicate a Shahgol
campaign/landing experience.

It is a user-facing web frontend, not a backend service.

## Technology

- Next.js `15.5.9`
- React `19.x`
- TypeScript
- Tailwind CSS `4.x`
- `cookies-next`
- Docker standalone Next.js deployment
- Internal Node `22.13.1-alpine` base image

## Confirmed User Flow

- Landing page shows campaign artwork and a registration button.
- User enters mobile number.
- Frontend requests OTP:
  - `GET {NEXT_PUBLIC_API_BASE_URL}/festival/0{phone}/otp`
- OTP page verifies OTP:
  - `POST {NEXT_PUBLIC_API_BASE_URL}/festival/0{phone}/otp`
  - body includes `otp` and `type: shahgol`
- On OTP success, frontend stores `access_token` cookie.
- Participant-code page posts user info:
  - `POST {NEXT_PUBLIC_API_BASE_URL}/festival/info`
  - body includes MSISDN, campaign type, and access token
- Response displays `registration_number`.

## Routes

Observed routes:

- `/`
- `/register`
- `/otp`
- `/participant-code`
- `/version`
- `/api/health`

Middleware behavior:

- If `access_token` cookie exists, users are redirected to
  `/participant-code`.
- If `access_token` cookie is missing and the user requests
  `/participant-code`, they are redirected to `/`.
- API, images, fonts, favicon, and Next internals are excluded from the
  middleware matcher.

## Configuration

Important environment variable:

- `NEXT_PUBLIC_API_BASE_URL`

Cookie names used:

- `phone`
- `ttl`
- `access_token`

## Deployment

- Dockerfile builds a standalone Next.js output.
- Runtime runs as non-root `nextjs` user.
- Exposes port `3000`.
- Healthcheck calls `/api/health`.
- `next.config.ts` sets `output: "standalone"`.
- Global `Cache-Control: no-store` header is configured for all paths.

## Product / Design Notes

- Uses FilmNet logos and Shahgol campaign visual assets.
- UI text is Persian.
- Uses responsive image variants for campaign background, logos, OTP screen,
  register button, participant number screen, and form/input visuals.

## Production Risk Notes

- `access_token` is stored in a client-readable cookie via `cookies-next`;
  cookie security attributes such as `secure`, `sameSite`, and `httpOnly`
  should be reviewed for the campaign threat model.
- The participant-code request sends the token in the JSON body rather than a
  standard authorization header; backend expectations should be validated.
- OTP and festival endpoints are controlled by `NEXT_PUBLIC_API_BASE_URL`; the
  backend owner is not identified in this repo.

## Needs Validation

- Whether this Shahgol campaign is active, historical, or reusable for future
  campaigns.
- Backend service that owns `/festival/*` endpoints.
- Campaign owner and expected lifecycle.
- Whether participant code generation has anti-abuse/rate-limit protections
  server-side.
- Whether the token cookie requires stricter attributes.
- Production deployment URL and release process.
