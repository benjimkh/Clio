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
  - "neptune-subscriptions"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-subscriptions.md
source_sha: 1fced26be35bc7149188e22b1eef59c67b042a179706eff1656120d814e06c71
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/subscriptions

## Repository

- Namespace: `neptune`
- Repository: `subscriptions`
- Local path: `source-repos/neptune/subscriptions`
- Branch inspected: `develop`
- Inspection mode: read-only source scan

## Summary

`neptune/subscriptions` is a .NET subscription, payment, voucher/discount, and
cinema online ticketing service. It includes public gRPC APIs, internal REST
admin APIs, payment callback web endpoints, background message consumers, and a
mock payment app.

This repository appears to be the owner of Anouk's `/subscription-service` and
`/subscription-service/cinema-online` domains, but the exact gateway route
mapping still needs production validation.

## Confirmed From Code

### Solution / Projects

The solution file is `Neptune.Subscriptions.sln`.

Projects include:

- `Subscription.Api`
- `Subscription.Api.Internal`
- `Subscription.Web`
- `Subscription.Worker`
- `Subscription.Mock`
- `Subscription.Application`
- `Subscription.Application.Contract`
- `Subscription.Application.Queries.EF`
- `Subscription.Application.Subscribers`
- `Subscription.Domain`
- `Subscription.Infrastructure`
- `Neptune.MapsterGrpcMappers`

### Technology Stack

- .NET 5 target framework in project props.
- Runtime Docker images use FilmNet's internal .NET 7 ASP.NET base image.
- ASP.NET Core.
- gRPC.
- MediatR command/query handlers.
- Entity Framework Core and SQL Server.
- Dapper.
- Elasticsearch/NEST.
- Redis and RedLock.
- RabbitMQ/EasyNetQ through FilmNet/Neptune message broker helpers.
- Consul key/value configuration helper.
- Sentry logging.
- Quartz for optional scheduled notification jobs.
- Komodo cache helpers.
- Mapster and AutoMapper.

### Runtime / Deployment

Deployable projects with Dockerfiles:

- `Subscription.Api`
- `Subscription.Api.Internal`
- `Subscription.Web`
- `Subscription.Worker`

GitLab CI includes shared templates from `DevOps/DevOps`:

- `neptune/subscription/subscription-build.yml`
- `neptune/subscription/subscription-build-7.yml`
- `neptune/subscription/subscription-dockerize.yml`
- `neptune/subscription/subscription-deploy.yml`

Runtime configuration can come from local JSON in `standalone` mode, or from
Consul key/value configs for local, stage, develop/kuber, and default
environments.

The repository has a `Protos` submodule pointing to `neptune/grpc-contract` on
the `prod` branch.

### Public API

`Subscription.Api` exposes gRPC services:

- `SubscriptionsGrpcService`
- `CinemaTicketGrpcService`
- `__AboutGrpcService`

Confirmed gRPC capabilities include:

- validate discount/voucher codes
- redeem voucher code
- list subscription plans
- list subscription plan groups
- list subscription plans for API clients
- create subscriptions
- verify subscriptions
- get subscription history/status/details
- create and inspect cinema online tickets
- create cinema online tickets by bank payment or in-app purchase
- get ticket invoice and transaction information

### Internal Admin API

`Subscription.Api.Internal` exposes REST controllers for backoffice/admin use:

- `discount-policies`
- `voucher-policies`
- `subscription-plans`
- `subscription-plan-groups`
- `subscriptions`
- `cinema-online`
- `ticket-discount-policies`
- `ticket-voucher-policies`
- `videoContent`
- `__about`
- `__health`

Confirmed internal admin capabilities include:

- manage subscription plans and groups
- manage visible-for policies and sub-plans
- manage plan discount rules
- manage discount policies and generated discount codes
- export discounts to CSV
- manage voucher policies and generated vouchers
- export vouchers to CSV
- create/administer user subscriptions
- suspend subscriptions
- view subscription stats, histograms, active users, and reports
- manage cinema online tickets
- create user tickets by admin
- manage ticket discount policies and ticket voucher policies

### Payment Web Endpoints

`Subscription.Web` exposes payment callback/page controllers:

- `SubscriptionPayment`
- `SubscriptionPayment2`
- `CinemaOnlinePayment`
- `__about`

It sets path base to:

- `/payment-gateway-v3`

Confirmed payment-related integrations/classes include:

- Saman gateway
- Vandar gateway
- Tara gateway
- Digipay refund flow in subscription suspension logic
- mock payment provider when payment mock is enabled

### Worker / Messaging

`Subscription.Worker` runs background message subscribers.

Confirmed subscribers include:

- `GenerateVouchersMessage`
- `GenerateDiscountsMessage`
- `UsedDiscountMessage`
- `SendActivationSmsMessage`

Additional subscriber code exists for cinema online ticket bought SMS handling.

The service publishes messages for:

- generated vouchers
- generated discounts
- used discounts
- activation SMS
- active subscription
- suspended subscription
- cinema online ticket bought events

### Domain Model / Data

Confirmed domain areas:

- subscriptions
- subscription data/history
- subscription plans
- subscription plan groups
- subscription plan visibility
- discount policies and discount codes
- voucher policies and vouchers
- used discounts
- used vouchers
- cinema online tickets
- user tickets
- payment transactions
- VAT
- automation SMS logs

`SubscriptionDbContext` contains tables/entities for:

- `VoucherPolicies`
- `Vouchers`
- `DiscountPolicies`
- `Discounts`
- `Subscriptions`
- `SubscriptionPlans`
- `SubscriptionPlanGroups`
- `SubscriptionPlanDiscounts`
- `UsedVouchers`
- `UsedDiscounts`
- `AutomationSmsLog`
- `Tickets`
- `UserTickets`
- `Transactions`
- `Vats`

### In-App Purchase

Confirmed in-app purchase integrations:

- Cafe Bazaar
- Myket

Cafe Bazaar token handling uses Redis caching and database fallback/storage.

### Notifications

The service integrates with FilmNet/Neptune notification SMS gRPC service.

Confirmed notification areas:

- activation SMS
- suspended subscription SMS
- automated SMS before/after subscription expiry
- cinema online ticket payment SMS

### Data Stores / Integrations

Confirmed dependencies by configuration/code:

- SQL Server
- Elasticsearch
- Redis
- RabbitMQ
- Consul
- Sentry
- SMS notification gRPC service
- Cafe Bazaar API
- Myket API
- Saman payment gateway
- Vandar payment gateway
- Tara payment gateway
- Digipay refund API
- `neptune/grpc-contract`

### Tests

No dedicated test project was found in the initial scan. Package references for
xUnit and Moq exist in shared build targets, but the repository scan did not
find a clear production test suite.

## Inferred From Code

- This repository likely owns Anouk's `/subscription-service` routes.
- This repository likely owns Anouk's `/subscription-service/cinema-online`
  routes.
- `Subscription.Api` is probably consumed by backend services through gRPC.
- `Subscription.Api.Internal` is probably exposed to Anouk through the
  backoffice gateway.
- `Subscription.Web` is likely the browser-facing payment gateway/callback
  surface.
- The service appears production-critical because it owns entitlements,
  purchases, discounts, vouchers, payments, cinema tickets, and subscription
  reporting.

## Needs Human Validation

- Which production hostnames route to `Subscription.Api`,
  `Subscription.Api.Internal`, `Subscription.Web`, and `Subscription.Worker`?
- Does `neptune/backofficeapigateway` route all `/subscription-service` traffic
  to `Subscription.Api.Internal`?
- Which clients call `Subscription.Api` gRPC directly?
- Which payment gateways are active today: Saman, Vandar, Tara, Digipay, or a
  subset?
- Which Android markets currently use subscription in-app purchase through this
  service?
- Is Cafe Bazaar and Myket support production-active?
- Is Netbox or Homa integrated here, elsewhere, or not yet?
- What is the source of truth for subscription state during/after migration from
  `scrat/scrat`?
- Are Scrat import paths still active or historical?
- Which notification jobs are active in production?
- What is the official test strategy for this service?

## Production Risks / Sensitive Areas

- The service owns subscription entitlements and payment flows.
- Bugs in discount/voucher validation can create revenue leakage.
- Bugs in payment verification or refund flows can create financial/accounting
  risk.
- Worker/message failures can affect discount/voucher generation and SMS flows.
- The code enables EF sensitive data logging in repository setup; production
  behavior should be reviewed.
- Configuration files contain connection strings and secret-like values. These
  values must not be copied into the knowledge base.
- Payment gateway documentation exists in the repository and may contain
  integration details that should be handled carefully.

## Suggested Knowledge Base Updates

- Treat `neptune/subscriptions` as the confirmed subscription/payment domain
  service.
- Link it to Anouk subscription, cinema online, discount, voucher, and report
  modules.
- Add subscription/payment ownership questions for backend, DBA, DevOps, QA,
  and product approval workflows.
