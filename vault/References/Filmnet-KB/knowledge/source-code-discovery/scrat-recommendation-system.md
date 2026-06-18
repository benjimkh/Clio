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
  - "scrat-recommendation-system"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/scrat-recommendation-system.md
source_sha: a12f20c8962b2a9e2a29b20ac5f8861798bf2e49c1afb2305186bb57bb8bb77e
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: scrat/recommendation-system

## Repository

- namespace: `scrat`
- repository: `recommendation-system`
- local path: `source-repos/scrat/recommendation-system`
- inspected branch: `main`
- scan type: read-only source inspection
- scan status: initial scan completed

## High-Level Classification

This repository is a small Python batch-script style recommendation/similarity
job for FilmNet video contents.

Confirmed:

- Python scripts, not a web API service.
- No Dockerfile, CI file, scheduler deployment file, or service wrapper was
  found.
- README is still the default GitLab template and does not document production
  usage.
- `similarity.py` appears to be the most complete/current script because it
  contains the daily scheduler and the fullest feature set.

## Technology Stack

Confirmed dependencies:

- pandas
- SQLAlchemy
- NumPy
- PyTorch
- scikit-learn
- Hugging Face Transformers
- Persian stopwords package
- SciPy
- Elasticsearch Python client is imported in source, but not listed in
  `requirements.txt`.
- `schedule` is imported in source, but not listed in `requirements.txt`.
- `pyodbc` is required by the SQLAlchemy connection string, but not listed in
  `requirements.txt`.

## Data Sources

Confirmed:

- Reads from SQL Server database/schema references named `Filmnet-Scrat`.
- Reads video content data from `VideoContents`.
- Joins content categories through `VideoContentCategories` and `Categories`.
- Joins people/roles through `VideoContentPersonRoles`, `Persons`, and
  `PersonRoles`.
- Uses SQL filters for non-deleted categories/content, published content status,
  and related content normalization.
- Uses a database function named `fnIsExclusive` to mark exclusive content.
- Derives cinema-online flag from category title markers.

## Recommendation Logic

Confirmed:

- Uses `HooshvareLab/bert-fa-zwnj-base` to generate Persian summary embeddings.
- Cleans text summaries before embedding.
- Parses actor/person names by roles such as actor, director, producer, writer,
  and other.
- Splits category titles into genre, country, and type/category-zero style
  features.
- Applies explicit feature weights for title, summary, year, content type,
  country, genre, type/category-zero, and person roles.
- Uses TF-IDF vectorization and Truncated SVD dimensionality reduction for
  selected text/categorical feature columns.
- Uses nearest-neighbor search and cosine similarity style scoring.
- Computes per-feature similarity scores including summary, year, type, actor,
  director, producer, writer, other people, genre, country, type/category-zero,
  age restriction, exclusivity, cinema-online, and combined features.
- `similarity.py` biases similar-content selection around exclusivity and
  cinema-online matching.
- Default similar count is `11`, including the source content itself.

## Outputs

Confirmed:

- Inserts similarity rows into SQL Server table `dbo.VideoContentsSimilarity`.
- Upserts JSON-like similarity documents into Elasticsearch index
  `video-contents-similarity`.
- Elasticsearch document IDs are constructed from content ID and similar content
  ID.
- Records include `contentId`, `similarContentId`, feature-level similarity
  scores, combined similarity, and creation timestamp.

## Runtime / Scheduling

Confirmed:

- `similarity.py` includes an in-process scheduler using the `schedule` package.
- The script schedules `main()` daily at `03:00`.
- No deployment process, supervisor, cron definition, Dockerfile, Kubernetes
  manifest, or systemd unit was found.

## Security / Secret Handling

High-risk finding:

- SQL Server credentials and internal host addresses are hardcoded directly in
  Python scripts.
- Elasticsearch host configuration is hardcoded in source.

Values were not copied into this knowledge base. These should be removed from
source control and rotated/reissued if still valid.

## Code Quality / Operational Notes

Observed:

- There are several similarly named script versions:
  `videocontents_similarity.py`, `videocontents_similarity2.py`,
  `videocontents_similarity3.py`, `videocontents_similarity4.py`, and
  `similarity.py`.
- No package structure, tests, configuration layer, logging/metrics contract,
  retry strategy, or deployment wrapper was found.
- Some runtime dependencies appear to be missing from `requirements.txt`.
- Existing scripts are tightly coupled to production-like database/index names.

## Tests / Verification

Observed:

- No test files were found.
- No automated test command or CI configuration was found.

Not run during this scan:

- The Python scripts were not executed because they connect to production-like
  databases and Elasticsearch targets and contain hardcoded credentials.

## Inferred

- This repository likely generates "similar contents" / recommendation data for
  the catalog rather than serving recommendations online.
- Downstream clients or APIs likely read `VideoContentsSimilarity` or the
  `video-contents-similarity` Elasticsearch index.
- The job is operationally risky in its current form unless wrapped by external
  scheduling/configuration not present in this repository.

These inferences need team validation before being treated as architecture
facts.

## Needs Validation

- Is this job active in production today?
- Which script is the canonical production entrypoint?
- Where and how is the job deployed and scheduled?
- Who owns recommendation quality and approval of feature weights?
- Which services or clients consume `VideoContentsSimilarity` and/or
  `video-contents-similarity`?
- Should similarity data be written to SQL Server, Elasticsearch, or both?
- What is the refresh SLA and failure-alerting policy?
- How should credentials and target hosts be configured securely?
- Should old script versions be archived or removed?
- What automated tests or offline evaluation metrics should exist?
