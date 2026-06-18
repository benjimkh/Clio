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
  - "filmnet-vod-payment"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-vod-payment.md
source_sha: 899a62bc0a538c00eb76bc646cc1f16875fe050b61341ea4b9662180d0136e26
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-vod/payment

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/payment`
- Local path: `source-repos/filmnet-vod/payment`
- Scan status: initial read-only source scan completed
- Scan date: 2026-05-15
- Source branch rechecked: `prod`

## High-Level Classification

`payment` is a .NET payment platform repository for FilmNet VOD. It contains
public/internal payment HTTP surfaces, a gRPC payment API, payment gateway
clients, direct-debit flows, store/in-app purchase processing, workers, database
models, and integration documentation.

It appears broader and older than a single bounded service, but source code
indicates production-grade payment responsibilities.

## Technology

- C# / .NET
- ASP.NET Core REST APIs and Razor Pages
- gRPC
- Entity Framework Core / SQL Server
- Redis and distributed/cache helper libraries
- RabbitMQ helper libraries
- Elasticsearch helper registration
- Consul configuration helper
- Sentry logging
- Dockerfiles for deployable services/workers

## Major Projects Observed

- `Filmnet.VOD.Payment.Web`: REST/payment callback web application.
- `Filmnet.VOD.Payment.Api`: gRPC payment API plus REST diagnostics.
- `Filmnet.VOD.Payment.Application`: payment, subscription, direct-debit, and
  PSP application services.
- `Filmnet.Vod.Payment.Application.Contract`: shared service contracts and DTOs.
- `Filmnet.VOD.Payment.Infrastructure`: infrastructure services, cache,
  payment domain helpers, RabbitMQ helpers, encryption, object pools, and PSP
  support.
- `Filmnet.VOD.DB.Subscription`: EF model for Neptune subscription/payment
  tables.
- `Filmnet.VOD.DB.Filmnet_Scrat`: EF model for Scrat-related data.
- Gateway/client libraries:
  - `Filmnet.VOD.Payment.Mellat`
  - `Filmnet.VOD.Payment.Saman`
  - `Filmnet.VOD.Payment.Snapp`
  - `Filmnet.VOD.Payment.TaraClient`
  - `Filmnet.VOD.Payment.VandarClient`
  - `Filmnet.VOD.Payment.OzoneCard`
  - `Filmnet.VOD.Payment.Done`
  - `Filmnet.VOD.Payment.Digipay`
- `Filmnet.VOD.Payment.Tara.Web`: Tara-specific web/callback surface.
- `Filmnet.VOD.Payment.Worker.Subscription`: production-branch appsettings-only
  worker/config area for subscription-related scheduled jobs; executable source
  files were not visible in the `prod` branch scan.
- `Workers/Filmnet.VOD.Payment.Worker.CafeBazaar`: store/in-app purchase
  processing worker.
- `Workers/Filmnet.VOD.Payment.Worker.Withdrawer`: direct-debit/withdrawal
  retry and scheduled worker set.

## Confirmed Responsibilities From Code

- Return active payment gateways for a subscription plan and user context.
- Create payment requests and payment transactions.
- Fetch existing payment transactions.
- Register store purchases.
- Calculate or return remaining subscription information.
- Generate Done temporary-token-buy values.
- Handle callbacks/redirects for multiple payment providers.
- Support direct-debit account registration, cancellation, retry, scheduled
  withdrawal, SMS notification, and gift-subscription activation flows.
- Process CafeBazaar/Myket store purchase tokens and create subscriptions using
  the subscription gRPC client.
- Read/write Neptune subscription/payment data through SQL Server EF models.
- Use Redis for cache/token/helper state.
- Publish or consume RabbitMQ messages for payment/subscription side effects.

## API Surface

### gRPC

`Filmnet.VOD.Payment.Api/Protos/PaymentGrpc.proto` defines
`PaymentGrpcService`:

- `GetPaymentActiveGateWays`
- `CreatePaymentRequest`
- `CreatePaymentTransaction`
- `GetPaymentTransaction`
- `RegisterStorePurchase`
- `GetPaymentRemainingSubscription`
- `GetDoneTemporaryTokenBuy`

Key request/response data includes subscription plan, MSISDN, user ID, IP
address, discount code, gateway code, package ID, return/fail callback URLs,
transaction ID, bank-related MSISDN, referral data, price/effective price/VAT,
store purchase token, store, client platform, and Done temporary-token-buy data.

### REST / Web

`Filmnet.VOD.Payment.Web` exposes payment and callback endpoints through
controllers and Razor Pages. Observed callback/provider paths include:

- Snapp
- Saman
- Saman cinema online
- Mellat
- Mellat cinema online
- Ozone
- Done
- Digipay
- direct-debit cancellation/reload/register-bank-user flows

`Filmnet.VOD.Payment.Tara.Web` appears to provide Tara-specific pages,
callbacks, and controller endpoints.

## Payment Providers / Integrations

Confirmed provider/client domains from source:

- Mellat
- Saman
- SnappPay
- Tara
- Vandar
- OzoneCard
- Done
- Digipay
- CafeBazaar in-app purchase
- Myket store purchase handling path in the CafeBazaar worker

## Data Stores And Dependencies

Confirmed from source:

- SQL Server:
  - Neptune subscription/payment database
  - Scrat database
- Redis:
  - cache and provider-token/state handling
- RabbitMQ:
  - payment/subscription side-effect messages
- Elasticsearch:
  - helper/client registration exists; exact active usage needs validation
- gRPC:
  - subscription service client generated from Neptune subscription contracts
- Consul:
  - configuration source for non-standalone deployments

Important table/model areas observed in EF generated code:

- subscriptions and subscription plans
- payment transactions
- payment gateways and gateway groups
- direct-debit providers/accounts/transactions/history/cancelation
- withdrawal tables and withdrawal notification tables
- Digipay payment transaction table
- Tara transaction tables
- external payment request tables
- store subscription message table
- voucher/discount policy and usage tables

## Deployment / Configuration

Observed deployable components:

- `Filmnet.VOD.Payment.Web`
- `Filmnet.VOD.Payment.Api`
- `Filmnet.VOD.Payment.Tara.Web`
- `Filmnet.VOD.Payment.Worker.CafeBazaar`
- `Filmnet.VOD.Payment.Worker.Withdrawer`
- `Filmnet.VOD.Payment.Worker.Subscription` configuration exists on `prod`, but
  no worker source files were visible in the scanned branch.

Observed configuration patterns:

- `DEPLOY_ENV=standalone`: reads local `appsettings.json`.
- debug builds use local Consul configuration files.
- `DEPLOY_ENV=kuber`: uses develop Consul configuration.
- production-style deployment uses production Consul configuration paths or
  mounted `config/*` files depending on component.
- Kestrel ports are configured from `Url:RestPort`, `Url:GrpcPort`, and
  optional command-line arguments.

Important config keys by name only:

- `ConnectionStrings:NeptuneSubscription`
- `ConnectionStrings:FilmnetScratConnectionSql`
- `ConnectionStrings:Elastic`
- `Redis:Connection`
- `Redis:CachePrefix`
- `Rabbit:Connection`
- `Url:Ip`
- `Url:RestPort`
- `Url:GrpcPort`
- `PaymentConfiguration:*`
- `BankingConfiguration:*`
- `InAppPurchase:CafeBazaar:*`
- `CronExpressions:ExecuteReadSSOAndCreateSubscriptionCron`
- `SSOSubscription:*`
- `GiftSubscription:*`
- `SubscriptionsCampaignSMS:*`
- `Subscription:BaseAddress`
- `Subscription:RetryCount`
- provider-specific callback URLs and credentials

## Relationship To Other Systems

Confirmed:

- Uses Neptune subscription gRPC contracts/client for subscription creation in
  store/in-app purchase flows.
- Shares responsibility boundaries with subscription-plan, transaction,
  discount, voucher, and direct-debit data in the Neptune subscription database.

Needs validation:

- Exact division of responsibility between this repo,
  `neptune/subscriptions`, and `filmnet-vod/filmnet.vod.subscription`.
- Which payment surfaces are currently active and which are legacy.
- Which FilmNet clients call the gRPC API versus the REST/Web callback surface.

## Production Risk Notes

- Payment flows are production-critical and directly affect money movement,
  subscriptions, entitlement, and user trust.
- Source includes credential-looking values and provider docs/config samples.
  Values were not copied into this knowledge base.
- Some EF contexts enable sensitive-data logging.
- Multiple providers and callback paths increase regression risk; changes should
  require automated tests plus provider-specific manual QA where possible.
- Direct-debit and withdrawal workers should be handled with explicit approval
  gates and production runbooks.
- The `prod` branch contains additional subscription-worker configuration with
  credential-looking values and SMS/gift/SSO subscription settings. Values were
  not copied into this knowledge base.

## Needs Validation

- Active provider list in production.
- Current owner/team for payment platform and provider integrations.
- Which deployment units are live today.
- Active callback URLs and routing behind each provider.
- Whether `Filmnet.VOD.Payment.Web` or `Filmnet.VOD.Payment.Api` is the primary
  integration surface for clients/backends.
- Current direct-debit provider(s), retry policy, and alerting.
- Store purchase behavior for CafeBazaar, Myket, and any other Android markets.
- Whether `Filmnet.VOD.Payment.Worker.Subscription` is a live component,
  incomplete deployment artifact, or legacy configuration.
- Active behavior for gift subscription, SSO subscription, and subscription
  campaign SMS settings.
- How payment state reconciles with `neptune/subscriptions`.
- Test coverage and provider sandbox/staging process.
- Secret cleanup/rotation status for checked-in credential-looking values.
