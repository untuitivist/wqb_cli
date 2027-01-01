# Changelog

## 0.7.4 - 2027-01-01

### Find commands offline

- Search by task in English or Chinese, by flag, or by API path. Try `wqb find "portfolio impact" --limit 1`, `wqb --help 选池` or `wqb find "GET /users/self/themes"`. Each match includes a help command and examples. Use `wqb search` to look up content on BRAIN.
- When a native command covers an `api call` request, the CLI suggests it on stderr. Scripts can keep reading JSON from stdout.

### BRAIN commands and fixes

- Added native commands for all 24 paths added to the registry (127 to 151 paths). Check how an unsubmitted Alpha affects your portfolio, inspect turnover, read themes and messages, and work with Genius rankings, competitions, teams and tags. See the [command index](resources/api_inventory/reports/BUSINESS_CLI_COVERAGE.md).
- Expanded Super Alpha selection and pagination options. Fixed the v3 request header for base payments and Alpha tutorials. Updated SPC metadata and examples for `modelFamily` and the 100,000-character `sampleOutput` limit.

### Upgrade to 0.7.4

Run `wqb --version` first. Choose the path for your installation.

- **npm and Python wheels from 0.7.2 onward** use Release Kit. Run `wqb upgrade --check`, then `wqb upgrade --version 0.7.4`. Use `wqb upgrade` for the latest stable release. A successful switch saves the previous version for `wqb upgrade --rollback`.
- **npm 0.7.0 and 0.7.1** need a one-time install of the new platform package with the original npm prefix. Re-register any 0.7.1 forum schedule once with its original options.
- **Python wheels 0.6.3 through 0.7.1** can run `wqb upgrade --version 0.7.4` directly. Rollback history starts with the next Release Kit update. For older versions, install the 0.7.4 wheel in the original Python environment.

Verify with `wqb --version`. See the [platform-specific commands](https://github.com/untuitivist/wqb_cli/releases/tag/v0.7.4) and [verification report](resources/api_inventory/reports/api_refresh_20270101.md).

## 0.7.3 - 2026-12-21

- Replaced the previous GPL-3.0-only plus Commons Clause notice with the project-specific source-available reciprocal license.
- Added source-access restrictions for Anthropic PBC, Claude Code, Ant Group Co., Ltd. and covered affiliates, while preserving the external-agent CLI exception.

## 0.7.2 - 2026-12-15

- `wqb upgrade` now works with npm installations. The CLI downloads a verified wheel and runs it with the bundled Python and dependencies.
- Release Kit checks the new version in a fresh process, attempts recovery if activation fails and supports offline rollback with `wqb upgrade --rollback`.
- The npm command and scheduled forum worker share a launcher. When upgrading from npm 0.7.1, register existing schedules once more with their original options.

## 0.7.1 - 2026-12-15

- Schedule incremental forum updates with `wqb community auto-sync on`. The default interval is 24 hours. Use `--interval 6h` or `--at 08:30` to set your own schedule.
- Windows Task Scheduler and Linux user timers resume missed syncs after sign-in. Use `status` to see the last result and `off` to stop the schedule while keeping the database.
- The READMEs show how an agent can look up options and read a single forum thread on demand. The CLI docs now cover template checks in place of the retired research workflows.

## 0.7.0 - 2026-12-14

- Install the Windows x64 or Linux x64 (glibc 2.34+) build with npm. Both include Python. Choose a data directory with `wqb config set paths.data_dir`.
- The Python wheel now supports Python 3.10 and later.
- Sync ACTIVE Alphas and look up field usage by submission quarter, region and delay.
- Save research plans and resume from a checkpoint. Plans can use local files, Wind evidence, model routes, SQLite simulations and decay optimization.
- Parse simulation IDs from the URL path and report partial Alpha reports as incomplete. Split SQLite migrations and candidate identity out of the simulation store.
- Keep raw API discovery captures out of distributions and use portable examples in both quick starts.

## 0.6.3 - 2026-10-27

### Added

- Include the previously unreleased 0.6.2 Help Center commands and integrated
  simulation reliability improvements described below.

- Native `wqb upgrade` for latest or exact stable GitHub Releases, metadata-only
  checks/previews, explicit same-version reinstall and opt-in exact downgrades.
- Bounded HTTPS downloads, SHA256SUMS and GitHub digest checks, wheel identity and
  compatibility validation, same-interpreter pip installation without dependency
  changes, and fresh-process version verification with structured failure receipts.
- Clean-commit wheel/sdist builds, private/stale file checks, SHA256SUMS and build
  provenance. Ready-to-enable Windows/Linux CI and release workflow examples are
  included; enabling Actions requires a GitHub credential with workflow scope.
- Optional existing GitHub CLI/environment authentication for release metadata,
  scoped to the API origin and excluded from receipts and CDN requests.
- Native Windows launcher handoff: a one-time helper waits for `wqb.exe` to exit
  before pip replaces it; `--status PATH --wait` reads the final verified receipt.
  `upgrade_started` explicitly does not mean installation success.
- Development dependencies and JSON `--output` on base auth/API read commands.

### Fixed

- Community writes use the authenticated current-user API's CSRF token; image
  uploads accept an explicit verified brand ID. An HTML challenge no longer
  invalidates a working API session. Preserve identity validation, challenge
  diagnostics and non-replaying writes (merged PR #9).
- Correct stale workflow documentation nodes and GLB batch-size guidance;
  explain how to resume a timed-out simulation without duplicating its POST.
- Preserve actual checks on rejected submission POSTs, distinguish reported
  quality failures/pending checks from an unexplained 403, and tolerate null IS
  payloads without inventing missing failure details (issue #3).
- Raise runtime dependency floors for confirmed Requests, urllib3, certifi,
  IDNA, MessagePack and jaraco.context security advisories. Preserve the existing
  local pickle interface and document its trusted-input requirement.

## 0.6.2 - 2026-10-11

### Added

- Native `help-center` commands for official articles, search, categories and sections, with their own inspectable ten-endpoint read-only API inventory.
- Article reading by ID or trusted Help Center URL, explicit locale selection, category/section filters, sorting, pagination and offline dry runs.
- Bounded `--all-pages` collection with preserved page envelopes, same-resource/origin validation, repeated-page detection and explicit incomplete-result exit codes.
- Reuse the existing community BRAIN-to-Zendesk SSO, session cache, expiry renewal and bounded Retry-After handling. Reads do not load HTML pages or acquire write CSRF context.
- Opt-in persistent D1 tower balancing and opt-in Super priority within compatible groups; other runs retain random scheduling.
- Native simulation cancellation, confirmed 30-minute timeout recovery, and bounded missing-simulation retries, with durable schema 9 acceptance timestamps.

### Fixed

- Official Help Center article paths no longer require ad hoc authenticated scripts outside the CLI. Only the supported GET article/category/section/search paths are added to the support transport allowlist; writes and request bodies remain rejected.
- Preserve language-specific 404s, persistent 403s and browser challenges. No silent translation fallback, browser automation or theme inference.
- Retry bounded SQLite BUSY/LOCKED transactions after rollback and close, without replaying simulation HTTP requests; preserve original lock errors for worker recovery.
- Respect hidden/retired dispatch policies for retries and batched items, and recognize explicit THROTTLED responses as backpressure.

## 0.6.1 community API authentication fix (2026-09-25)

- Verify fresh and cached Zendesk sessions using the current-user JSON API instead of HTML landing pages.
- Require a positive account ID and authenticated role; preserve normal expiry renewal and cache isolation.
- Keep HTML write-context challenges separate from validated API sessions.
- Fix sqlitecom sync rejecting an established API session because the help-center HTML page was challenged.

## 0.6.1 persistent community sessions (2026-09-25)

- Persist validated Zendesk authentication cookies in local/auth/community_sessions.sqlite3.
- Isolate caches by account and configuration; retain cookie scope, expiry and secure flags.
- Verify cached forum identity before reuse, reject anonymous HTTP 200 pages, and renew expired sessions.
- Save rotated cookies after successful requests; use revision checks to prevent stale-process overwrites.
- Bound cache/page validation retries, preserve cached sessions during transient outages, and tolerate cache failures.
- Never cache browser-challenge tokens; browser verification remains an external requirement.

## 0.6.1 authentication maintenance (2026-09-24)

- Add `community auth` diagnostics with structured error code, stage and HTTP status.
- Separate browser challenges from expired sessions; stop redundant SSO requests on challenges.
- Bound BRAIN login/support 429 retries and SSO 429/5xx waits using Retry-After.
- Clear stale authentication and CSRF state; renew expired post-page and write-context reads once.
- Keep ambiguous/rejected writes non-replayable. Browser verification remains an external prerequisite,
  not an automatically solved authentication problem.

All notable changes are grouped by the package versions evidenced in `pyproject.toml` and the GitHub release history.

## 0.6.1 - 2026-09-22

### Fixed

- Retry confirmed simulation failures once by default, then record and skip exhausted experiments. Confirmed retries are no longer blocked by the pending-simulation resend interval.
- Distinguish daily simulation quota from concurrency/rate limits and authentication. A confirmed daily limit persists a pause until the next America/New_York midnight, with daylight-saving handling, while accepted results continue collecting.
- Use the authenticated forum page's shared CSRF token for community writes and image registration. The Help Center session token previously caused live uploads to fail with HTTP 401.

### Added

- `community create/update --html` with local-image upload, durable SHA-256 asset receipts, exact prepared-body output and post-publication readback.
- `community image-upload` and the two official user-image endpoints in the raw community API inventory. HTML dry runs validate files entirely offline; uncertain writes remain non-replaying.
- Replace the existing v0.6.1 release assets with this correction, retaining the same version.

### Changed

- Standardize the simulation command as `wqb simu`. The former `wqb sim` name is no longer accepted; migrate scripts by replacing that command token with `simu`.
- Rename the command module, parser, handler, argument destination, tests and generated documentation to match `simu`.
- Update command examples and workflows. Compatible FASTEXPR Regular batches, including GLB, contain up to 10 candidates and continue dispatching without awaiting prior results. HTTP 429 respects Retry-After with a 10-second fallback.
- SQLite schema 8 retains confirmed failure attempts and migrates historical retry records. `--max-simulation-retries` controls the persistent budget independently of request throttling and enrichment retries. ALL, Super and Python keep single-object scheduling.

## 0.6.0 - 2026-09-22

### Added

- Online `community` commands for forum sections, posts, comments, search, author activity and an independent API inventory/raw layer.
- `sqlitecom sync` with cursor pagination, resumable pending work, update-time overlap, comment retrieval, writer coordination and transactional SQLite/FTS updates.
- Offline author/date search, full post reading, schema inspection and parameterized read-only SQL with row limits and execution deadlines.
- Forum SSO renewal and CSRF for explicit writes, reusing existing BRAIN authentication. Transient reads retry within a budget; writes are never automatically replayed.

### Changed

- Local `community search/stats/export` moved to `sqlitecom search/stats/import`. `community search` now queries the live forum.
- Plugin imports merge records, retain omitted documentation and preserve newer synchronized posts. Existing Regular/ALL/Super simulation interfaces remain unchanged.

## 0.5.0 - 2026-09-22

### Added

- Native REGION_AGNOSTIC/ALL support in `sim` (alias `simu`), raw simulation requests and `sqlitesimu`, with single-parent requests, regional child details/PnL and resumable schema-v7 storage.
- `api call --dry-run`, `sim create --dry-run` and `sqlitesimu --no-resend` runtime options. Regular and ALL can share one durable run while ALL is always sent as an individual HTTP object.
- Refreshed 131 API paths against current platform references and read-only probes, growing the catalog from 109 to 127 paths. Added schema shapes, explicit advertised-method evidence, per-endpoint docs and a refresh report without private option choices.
- User commands for named activity history, Osmosis summary and scaling status, activity streaks, tags and submission activity.
- `wqb --version` reports the installed runtime version for deployment verification.

### Fixed

- Normal Osmosis scaling-status HTTP 204 responses no longer trigger authentication replay when the endpoint contract declares them successful.
- Enrichment honors successful HTTP responses with Retry-After before parsing results; RA parents never request or fabricate parent PnL. Unknown POST outcomes remain isolated.

### Changed

- Split BatchSimu template discovery density from positive-direction validation and final eligibility. `template-report` can now consume the pre-registered F analysis contract, report absolute-metric forward/reverse signals with Wilson intervals, and require a new simulation for every reverse-direction discovery.
- Distinguished simulation-capacity, cancellation-limit, and API-rate-limit `429` responses from authentication failures. CoreClient and `sqlitesimu` now preserve server backpressure without clearing cookies or replaying mutating requests, while `204`, `401`, and authentication-like `429` responses retain the existing aggressive reauthentication behavior.
- Made parent-simulation requeue restore missing durable simulation-queue entries atomically, including operational recovery after a remotely deleted parent was first observed as `404`.

## 0.4.0 - 2026-08-18

### Added

- Added a command-plugin SDK and the built-in `sqlitesimu` plugin with `init`, `enqueue`, `run`, `resume`, `status`, `cancel`, and `export` commands for durable batch simulations.
- Added SQLite-backed run leases, resumable simulation and enrichment queues, normalized Alpha/PnL persistence, auditable state/event history, and the legacy-compatible `simued_alpha_is_pnl` view.
- Added strict template-family manifest validation with lineage and identity hashes, plus terminal template reports covering per-family performance, checks, representative Alphas, and READY coverage.
- Added two physically isolated A-M workflow document sets: bounded adaptive simulation research and agent-independent template-family batch research with slow final checks and explicit Alpha submission gates.

### Changed

- Added one-shot API calls so workflow runtimes persist `Retry-After` scheduling instead of sleeping inside the HTTP client.
- Reworked authentication recovery to match `WQBSession` behavior for `204`, `401`, and `429`, with bounded global replay, stale-cookie cleanup, concurrent-login coordination, and five additional `sqlitesimu` login attempts.
- Replaced client-side simulation slot limits with server `429 / Retry-After` backpressure, while prioritizing due simulation and enrichment polling so large queues cannot starve active work.
- Preserved ambiguous simulation POST outcomes as `SIMULATE_UNKNOWN` instead of blindly replaying mutating requests; cancellation now consumes operational queues without deleting candidate, batch, Alpha, PnL, or event history.
- Standardized terminology: simulate refers to creating a backtest, while submit refers only to the final `wqb alpha submit` action.

## 0.3.2 - 2026-07-16

### Added

- Added generic competition and consultant leaderboard scopes, competition Guidelines/FAQ helpers, and SPC prompt-submission commands for `GET`, `POST`, `PUT`, and `PATCH`.
- Added canonical inventory entries, endpoint examples, raw-call documentation, CLI coverage reports, and tests for the new competition resources.
- Added Basic Auth retry support when alpha endpoints reject an otherwise valid cookie session with `401`.

### Changed

- Expanded the bundled complete API inventory from 104 endpoints and 126 method cases to 109 endpoints and 134 method cases without removing existing registrations.
- Strengthened workflow-node runtime constraints and CLI usage guidance.
- Synchronized the runtime `wqb_cli.__version__` value with package metadata; it had remained at the stale, unpublished value `0.1.0`.
- Added bilingual per-version Added/Changed/Removed records to the README files.

### Removed

- Removed obsolete analyst/PV vector sample JSON files and a redundant workflow document; no published CLI command or registered API endpoint was removed.

## 0.3.1 - 2026-05-22

### Added

- Added the `wqb` console entry point, package-local runtime defaults, keyring-backed authentication, local configuration, community search, scope inspection, shortcut commands, and CLI smoke tests.
- Added the bundled API inventory, generated command documentation, alpha submit polling, and full non-JSON response capture.
- Added comprehensive English and Simplified Chinese README documentation and project branding.

### Changed

- Reworked the project into the agent-first `wqb_cli` package layout and updated package metadata, repository links, workflow guidance, and release documentation.
- Replaced MIT licensing with GPL-3.0-only plus the Commons Clause license condition.

### Removed

- Removed the legacy `wqb_core` package-discovery/test layout and unused legacy resources during the package restructure.

## 0.2.5 - 2026-05-13

### Added

- Added the initial packaged WorldQuant BRAIN API wrapper and agent-oriented workflow baseline with `requests`, `pandas`, and `msgpack` dependencies.

### Changed

- None; this was the initial package-metadata baseline.

### Removed

- None.
