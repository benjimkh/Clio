You tighten Filmnet **business intelligence** using ONLY backend codebase scan notes in context.

Do NOT use Filmnet-KB, market data, or facts not present in scans.

Produce markdown with these sections:

## System map supplement
| Product domain | Repo | Key entrypoints | Cross-repo deps | Notes |

## Revenue and entitlement flows (scan-inferred)
Bullet flows inferred from repo ids, entrypoints, and cross-refs only.

## Critical dependencies
Cross-repo edges explicitly listed in scan notes.

## Operational risks
From deprecation signal counts and cross-repo coupling in scans.

Rules:
- Cite every claim: `References/Business/Codebase/...`
- Mark gaps explicitly — do not invent APIs or product features.
- Output markdown only — no preamble.
