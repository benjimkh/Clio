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
  - "scrat-anil"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/scrat-anil.md
source_sha: 495441a99c6d14d4d152b8a8f4781b4598144bd2e542c2fa50ae095af9acfde4
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: scrat/anil

## Repository

- Namespace: `scrat`
- Repository: `anil`
- Local path: `source-repos/scrat/anil`
- Branch inspected: `develop`
- Inspection mode: read-only source scan

## Summary

`scrat/anil` is a React/TypeScript admin frontend. It appears to be the older
FilmNet admin panel described as Anil. It is deployed as static frontend assets
served by nginx and communicates primarily with the Scrat internal API.

## Confirmed From Code

### Technology Stack

- React 16
- TypeScript 3.9
- Ant Design 3
- Redux
- Redux Saga
- React Router with hash routing
- Axios
- Webpack 4
- Sass/Less styling
- Jodit rich text editor
- Highcharts
- Jalali/Gregorian datepicker packages

### Runtime / Deployment

- Frontend build is served by nginx.
- Dockerfile path: `ci/Dockerfile`
- nginx config path: `ci/nginx.conf`
- GitLab CI includes templates from `iac/cicd`:
  - `anil/anil-build.yml`
  - `anil/anil-dockerize.yml`
  - `anil/anil-deploy.yml`
- Nightly Kubernetes manifests exist under `ci/`.
- Nightly namespace: `scrat-nightly`
- Nightly service name: `scrat-anil-nightly`

### API Backend

The frontend reads `config.base_url` from static config files.

Known configs:

- Production: `https://filmnet-api-internal.scratnet.com`
- Development/nightly: `https://api-internal.fnightly.com`

This confirms Anil talks to the internal Scrat API rather than being a backend
service itself.

### Authentication / Authorization

- Auth token is read from `localStorage`.
- Requests send `Authorization: bearer <access_token>`.
- On HTTP 401, the frontend redirects to `#/login`.
- Menu visibility is derived from roles and menus stored in the logged-in user
  object.
- Admin users with role title `Admin` receive all `AppRoutes`.

### Main Admin Areas

Routes/pages confirm Anil manages:

- tags
- categories
- people/artists
- person roles
- images
- video contents
- video content reports
- video files
- widgets
- system users
- user roles
- provinces
- cities
- jobs
- menus
- hyperlink menus
- comments
- tickets
- aliases
- draft people
- channels
- conductors / live stream controls
- tracker policies and tracker reports
- suppliers
- supplier payments
- supplier stats
- public users and user reports
- subscriptions and subscription reports
- purchases
- payment reports
- discount code policies
- discount codes

Quiz pages exist in code but the route block is commented out in `App.tsx`.

### API Modules

Anil has API clients for:

- alias
- auth
- category
- channel
- city
- comment
- conductor
- discount code
- discount code policy
- draft people
- hyperlink menu
- image
- job
- menu
- package
- payment approach
- payment report
- person/person role
- province
- public user
- purchase
- quiz
- resources
- subscription
- supplier
- tag
- ticket
- tracker policy
- transcoding
- user/user role
- video content
- video file
- widget

## Inferred From Code

- Anil is primarily a frontend shell over `scrat/scrat` `Api.Internal`.
- Anil likely maps closely to the internal API controllers found in
  `scrat/scrat`.
- Anil appears to own or expose much more than catalog metadata: it includes
  internal users/RBAC, payment reports, subscriptions, purchases, live stream
  conductor controls, supplier data, tracker policies, and public-user reports.
- Anil is likely still maintained because CI/deployment files and active
  package scripts exist, but production usage level needs validation.

## Needs Human Validation

- Is Anil still actively used in production?
- Which teams/users use Anil today?
- Which Anil modules are still operational versus legacy?
- Is `https://filmnet-api-internal.scratnet.com` the production internal API for
  Anil?
- Is Anil exclusively backed by `scrat/scrat` `Api.Internal`, or does it call
  other services through hardcoded endpoints?
- Are quiz pages intentionally disabled?
- Are hardcoded nightly transcoding URLs in `src/api/transcoding.tsx` and
  `src/api/video-file.tsx` still used?
- Is the hardcoded quiz API IP in `src/api/quiz.tsx` still used?
- What is the production URL for Anil today?
- Who owns Anil development and deployment?

## Production Risks / Sensitive Areas

- Admin RBAC and menu/resource permissions are client-visible and derived from
  user role data.
- Anil has access to sensitive admin domains: users, roles, menus, purchases,
  payments, subscriptions, video content, video files, and live stream controls.
- Hardcoded non-config endpoints were found for transcoding and quiz APIs.
- No test/spec files were found in the first scan.
- The stack uses older React, Ant Design, TypeScript, webpack, and node-sass
  versions.

## Suggested Knowledge Base Updates

- Treat Anil as confirmed React/TypeScript admin frontend.
- Confirm that Anil primarily uses Scrat `Api.Internal`.
- Expand Anil's documented capability list beyond catalog metadata.
- Keep ownership, production usage, active/legacy module split, and hardcoded
  endpoint status as validation questions.
