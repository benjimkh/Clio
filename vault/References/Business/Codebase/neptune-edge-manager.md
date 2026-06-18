---
tags:
  - filmnet
  - business
  - codebase
  - neptune
  - develop
categories:
  - references
  - business
aliases:
  - "Backend scan: neptune/edge-manager"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: neptune/edge-manager
backend_vault_slug: neptune-edge-manager
backend_local_path: /Users/benji/Desktop/Develop/backend/neptune/edge-manager
---

# Backend scan: neptune/edge-manager

## Repository

- URL: `https://git.scratnet.com/neptune/edge-manager`
- Local path: `/Users/benji/Desktop/Develop/backend/neptune/edge-manager`
- Scan date: 2026-06-14
- Branch: `main`
- Commit: `1bea9f08d2fc`
- Files scanned (cap): 23

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `neptune/edge-manager` |
| Local clone | `/Users/benji/Desktop/Develop/backend/neptune/edge-manager` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/neptune/edge-manager` |
| Branch | `main` |
| Commit | `1bea9f08d2fc` |
| Vault scan | `References/Business/Codebase/neptune-edge-manager.md` |
| KB discovery | _(not mirrored — run `./run.sh sync-knowledge`)_ |
| Deep analyze | `./run.sh backend-analyze neptune/edge-manager` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]

### Cross-repo codebases
- `neptune/cdn-manager` → `References/Business/Codebase/neptune-cdn-manager.md`
- `neptune/notification-management` → `References/Business/Codebase/neptune-notification-management.md`
- `neptune/precache-manager` → `References/Business/Codebase/neptune-precache-manager.md`
- `neptune/subscriptions` → `References/Business/Codebase/neptune-subscriptions.md`
- `neptune/user-activity` → `References/Business/Codebase/neptune-user-activity.md`
- `neptune/vast` → `References/Business/Codebase/neptune-vast.md`
- `scrat/recommendation-system` → `References/Business/Codebase/scrat-recommendation-system.md`
- `scrat/scrat` → `References/Business/Codebase/scrat-scrat.md`

### Auto-learn (Clio)

When chat/graph answers are thin, Clio:
1. Resolves **Repo ID** / **Local clone** from this section
2. Reads controllers, gRPC, and `.proto` from the clone
3. Runs **14B** (LM Studio) and updates [[Code-analyzed features]] in this note

## Technology

- Go: 18 files
- Markdown: 1 files
- Protobuf: 1 files

## Solution / projects


## gRPC / Protobuf

- `proto/edge-manager.proto`

Methods:
- `GetUrl`
- `GetUrls`
- `GetVast`
- `GetVasts`

## Docker

- `Dockerfile`

## Cross-repo references

- `neptune/cdn-manager`
- `neptune/notification-management`
- `neptune/precache-manager`
- `neptune/subscriptions`
- `neptune/user-activity`
- `neptune/vast`
- `scrat/recommendation-system`
- `scrat/scrat`
## Deprecated / legacy signals

_No `[Obsolete]`, legacy paths, or explicit deprecation markers found in tier-1 scan._


## README excerpt

# Edge Manager

Edge Manager is a service designed to manage edge servers and content distribution. It provides HTTP and gRPC endpoints for managing and retrieving edge server information.

## Features

- Retrieve edge server information based on content URL
- Force update edges and contents
- Health check endpoints
- Integration with Graylog for logging

## Prerequisites

- Go 1.23 or higher
- Docker (for running the database locally)
- Graylog (for logging)

## Setup

1. Clone the repository:

    ```sh
    git clone https://github.com/farzandalaee/edge-manager.git
    cd edge-manager
    ```

2. Install dependencies:

    ```sh
    go mod tidy
    ```

3. Configure the application:

    Create environment variables with following content:

    ```yaml
    EDGE_MANAGER_DB_SERVER: "10.101.6.61"
    EDGE_MANAGER_DB_USER: "USER"
    EDGE_MANAGER_DB_PASSWORD: "PASS"
    ```

4. Run the application:

    ```sh
    go run main.go
    ```

## Usage

### HTTP Endpoints

- **GET /get-edge**: Retrieve edge server information based on content URL.
- **GET /force-update-edges**: Force update edges.
- **GET /force-update-contents**: Force update contents.
- **GET /ready**: Readiness check endpoint.

### gRPC Endpoints

Refer to the `proto/edge_manager.proto` file for the available gRPC endpoints.

## Testing

Run the tests using the following command:

```sh
go test ./...
```

## Logging

The application uses Graylog for logging. Ensure that your Graylog server is running and the `graylog_address` is correctly configured in the `config.yaml` file.

## License

This project is licensed under the MIT License.


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._
