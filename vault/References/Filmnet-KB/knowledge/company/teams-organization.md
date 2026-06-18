---
tags:
  - filmnet
  - general
  - filmnet-kb
categories:
  - teams
  - general
  - filmnet-kb
aliases:
  - "teams-organization"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/company/teams-organization.md
source_sha: 7b802dfd4b26966d29fb1b3ff9c6e0f68778899833ae5daf2d378b045aeb4453
synced_at: 2026-06-11T20:54:41+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Team Organization Knowledge Base

> Purpose:
This document defines FilmNet organizational structure, team ownership,
reporting hierarchy, and collaboration responsibilities.

Used by:
- Product planning
- Engineering planning
- QA planning
- Release planning
- Release Planning
- Incident Management

---

# 1. Executive Structure

## Leadership

### CTO / CPO
**Name:** [[People/Farzan Dalaee|Farzan Dalaee]]

Responsibilities:
- engineering leadership
- product leadership
- architecture governance
- roadmap execution
- technical approval
- delivery oversight
- incident escalation
- strategic product decisions

Notes:
- Product leadership is merged into CTO/CPO role
- No dedicated Head of Product currently

---

# 2. Organizational Hierarchy

```text
CTO/CPO
├── Backend Team
├── Frontend Team
├── Mobile Team
├── QA
├── DevOps
├── Infrastructure
└── DBA
```

Constraints:
- No dedicated Product team
- No dedicated Design team

---

# 3. Team Directory

## Backend Team

### Team Type
Engineering

### Team Lead
Masih Akbari

### Members
- Masih Akbari (Tech Lead / Team Lead)
- Kamran Abdi
- Mohammad Allah Verdi ("Mohammad CDN")

### Responsibilities
- backend APIs
- business logic
- auth related implementation
- entitlement logic
- admin backend logic
- integrations
- service development
- internal tooling

### Current Ownership Split
- Masih Akbari owns backend leadership and services that do not have a more
  specific named owner below.
- Kamran Abdi owns payment and subscription domains.
- Mohammad Allah Verdi ("Mohammad CDN") owns CDN Manager, transcoder-related
  backend work, and the backend for the new admin panel.

### Common Feature Ownership
Examples:
- API changes
- schema/business logic changes
- admin backend features
- auth/permission changes
- subscription and payment logic owned by Kamran Abdi
- CDN Manager, transcoder, and new admin backend logic owned by Mohammad Allah
  Verdi ("Mohammad CDN")
- recommendation backend changes

### Dependencies
- DBA
- DevOps
- Infrastructure
- QA
- Frontend
- Mobile

### Criticality
critical

---

## Frontend Team

### Team Type
Engineering

### Team Lead
Saman Maghsodian

### Members
- Saman Maghsodian
- Navid Yazdani
- Mahsa Yadegari

### Responsibilities
- web frontend
- web tv frontend
- admin frontend
- browser UX implementation
- frontend integrations

### Common Feature Ownership
- new user-facing UI
- admin panel UI
- forms
- dashboards
- feature toggles UI

### Dependencies
- Backend
- QA

### Criticality
high

---

## QA Team

### Team Type
Quality Assurance

### Lead
None

### Members
- Amir Sarshad

### QA Model
Manual testing only

### Responsibilities
- manual testing
- regression validation
- release validation
- bug verification

### Constraints
- no automated QA ownership
- single-person QA bottleneck risk

### Criticality
high

---

## Mobile Team

### Team Type
Engineering

### Team Lead
Hossein Tahmasebi

### Members
- Hossein Tahmasebi (Android / Team Lead)
- Milad Shabani (Android / Remote)
- Benyamin Mokhtari (iOS)

### Responsibilities
- Android application
- Android TV application
- iOS application
- mobile feature implementation
- mobile API integrations

### Unknown
- shared codebase?
- release ownership?
- final KMP target ownership across Android, Android TV, iOS, tvOS, and web/WASM

### Dependencies
- Backend
- QA

### Criticality
high

---

## DevOps Team

### Team Type
Platform / Operations

### Lead
No formal dedicated lead defined

### Members
- Mohammad Ziaee ("Mohammad DevOps")
- Erfan Mazraei

### Responsibilities
Mohammad Ziaee:
- CDN-related operations
- deployment operations
- platform operational support

Erfan Mazraei:
- development environment support
- operational engineering
- platform/deployment support

### Responsibilities (shared)
- CI/CD
- deployments
- release support
- infrastructure automation
- operational tooling
- kubernetes 

### Dependencies
- Backend
- Infrastructure

### Criticality
critical

---

## Infrastructure Team

### Team Type
Infrastructure

### Team Lead
Shahrokh Nemati

### Members
- Shahrokh Nemati
- Sina Hosseini
- Omid Zargari
- Nader Azad (Remote)

### Responsibilities
Shahrokh:
- storage
- virtualization
- infrastructure leadership

Sina:
- datacenter operations

Omid:
- datacenter operations

Nader:
- networking
- remote network administration

### Shared Responsibilities
- server operations
- storage systems
- virtualization
- networking
- datacenter infrastructure

### Dependencies
- DevOps
- Backend

### Criticality
critical

---

## DBA

### Team Type
Database Administration

### Owner
Amin Sobati (Remote)

### Responsibilities
- SQL Server administration
- backup/recovery support
- database maintenance
- performance troubleshooting
- schema operational support

### Dependencies
- Backend

### Criticality
critical

---

# 4. Missing Functions / Organizational Gaps

## Product
Status:
No dedicated product team

Current ownership:
CTO/CPO

Risk:
- product bottleneck
- requirement ambiguity risk
- execution context overload

---

## Design
Status:
No dedicated designer

Risk:
- UX consistency risk
- feature delivery slowdown
- frontend design ambiguity

---

## QA Automation
Status:
No dedicated automation QA

Risk:
- regression risk
- release confidence limitations
- manual testing bottleneck

---

# 5. Ownership Matrix

| Area | Primary Owner |
|------|---------------|
| Backend APIs | Backend |
| Business Logic | Backend |
| Auth Logic | Backend |
| Subscription Logic | Backend |
| Web UI | Frontend |
| Admin UI | Frontend |
| Mobile Apps | Mobile |
| Release Validation | QA |
| CI/CD | DevOps |
| CDN Operations | DevOps |
| Storage | Infrastructure |
| Networking | Infrastructure |
| Database Operations | DBA |
| Product Decisions | CTO/CPO |

---

# 6. Approval Rules

## Small Backend Change
Approval:
- backend lead

---

## Cross-Team Feature
Approval:
- CTO/CPO

---

## Infra / Delivery Changes
Approval:
- CTO/CPO
- Infra / DevOps stakeholders

---

## Database-sensitive Changes
Approval:
- Backend
- DBA
- CTO/CPO if risky

---

# 7. Incident Escalation

Playback issue:
Backend + DevOps + Infrastructure + CTO/CPO

API outage:
Backend + DevOps + CTO/CPO

Database issue:
Backend + DBA + CTO/CPO

Network issue:
Infrastructure + DevOps + CTO/CPO

Release issue:
QA + Backend + DevOps

---

# 8. Team Constraints

Known constraints:
- small engineering organization
- CTO handles product responsibilities
- no dedicated designer
- manual QA only
- some remote contributors
- cross-functional dependency concentration

---

# 9. Feature Planning Checklist

When planning a feature, evaluate:

- backend impact
- frontend impact
- admin UI impact
- mobile impact
- QA validation needs
- DevOps deployment impact
- infrastructure impact
- DBA impact
- incident risk
- ownership coordination
