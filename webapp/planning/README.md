# React port: planning index

**Checkpoint:** frontend milestones 1–9 and the subsequent application-independence change are complete. The next testing project is the [offline functional testing plan](offline-functional-testing.md), starting with the shared-opponent history regression.

## Current application boundary

All runnable code, configuration, dependency locks, assets, data and ordinary test fixtures for the React application belong to `webapp/`. Its `lemon_web` backend owns an independently maintained adaptation of the baseline domain functions. It neither imports the original `lemon` package nor proxies to port 5000. Only the optional repository comparison harness deliberately imports both apps. The earlier shared-service decisions below are historical, not setup instructions; see [PORTING.md](../PORTING.md) for current commands. Keep tracked files outside `webapp/` identical to `4792eea`.

Verified from a temporary standalone copy of only the tracked webapp sources, with no importable `lemon` package: `npm ci --ignore-scripts`, `npm run build`, `uv sync --locked --group test`, standalone launcher on 5001, a dashboard request and local cache creation, 7 unit/contract tests, and all five Chrome suites (home, history, dashboard, controls, cutover). Build errors no longer fall back to the original app. Baseline 26 Python and five JS checks passed independently. The optional benchmark ran both implementations with two disposable stores. No real Riot call, production deployment or performance verdict.

## Browser React phase (historical checkpoints)

Target: the browser renders complete views and owns UI interactions. The server owns credentials, Riot requests, cache writes, and statistics. A Python-free backend would be a separate server migration, not something React can safely replace in the browser.

| Chunk | Depends on | Status | Required acceptance checks |
| --- | --- | --- | --- |
| 5. Home page and client build | 1–4 | Complete | Local browser bundle mounts the whole page, shows all search error states, supports narrow screens, and submits the original Riot ID unchanged. Missing-build fallback works. |
| 6. Match-history data contract | 5 | Complete | Return a documented JSON view model using the same Python loader as HTML. Verify empty, invalid, cached, paginated, remake and upstream-error fixtures; no secrets or unused raw API payloads. |
| 7. React history page and controls | 6 | Complete | Render cards, rosters, scoreboard, summary, filters, pagination, and refresh/reset in the browser. Repeat history and controls checks without legacy templates or DOM scripts on the built path. |
| 8. React dashboard | 7 | Complete | Supply dashboard JSON and render ranked, unranked, partial and empty states in the browser. Verify navigation, identity and champion summaries against fixtures. |
| 9. Frontend cutover | 8 | Complete | Verify deep links, back navigation, error recovery, keyboard/mobile use and clean-build startup across all pages; retire obsolete UI code and document deployment prerequisites. |

**Chunk 9:** Removed the fragment generator and duplicate UI templates. All built pages load only their React entry; incomplete builds use the unchanged Python templates with a fallback header. Fixed a hidden dashboard link on mobile. Passed the original 26 Python and 5 JS checks, 2 history API tests, five Chrome fixture suites (`home`, `history`, `dashboard`, `controls`, `cutover`), and the three-route offline comparison (`--samples 3`). Verified clean tracked-source startup with `npm ci --ignore-scripts`, production build, `uv sync --locked` and `python -m webapp.run` on port 5001. No live Riot request, pixel-level parity claim, production deployment or performance verdict.

**Chunk 8:** Dashboard JSX renders the complete view from the same public profile and cache summary as `/api/dashboard`. The API returns HTTP 400 on missing/invalid input; HTML navigation redirects to home. Build, original Python (26) and JS (5) checks, history API (2) and `uv run --with playwright python -m webapp.check_dashboard` passed. Chrome covered empty, partial, unranked and ranked fixtures and navigation, not live Riot.

**Chunk 7:** Built `/matches` mounts React with an escaped JSON snapshot of the API model. Filters and expansion are local React state; paging, player links and POST controls preserve native navigation. Build, both Python suites (26 + 2), five JS checks, and all four Chrome fixture workflows passed, including a check that the legacy history script was absent. No live or visual parity sign-off.

**Chunk 6:** `/api/history` uses the original loader and presentation functions, then selects explicit UI fields. Offline cached/invalid/empty/error/remake/pagination and field-isolation tests passed (`uv run python -m unittest webapp.test_history_api`); build and baseline Python/JS suites passed. No live verification.

**Chunk 5 decisions and evidence:** the production build bundles React locally; the home route passes only app-relative URLs to a client mount point. The form uses a native GET rather than introducing a router for routes still served by Flask. Passed `npm --prefix webapp ci --ignore-scripts`, `npm --prefix webapp run build`, `uv run python -m unittest discover -s tests -q` (26), `node tests/match_history.test.js` (5), and `uv run --with playwright python -m webapp.check_<view>` for home, history, dashboard, and controls. Home checks cover all known error codes and an unknown code, 375px layout width, required input, encoded search, and missing assets. Local Chrome and synthetic data only; no live Riot, visual parity sign-off, or deployment.

## Earlier hybrid checkpoints (historical)

The React home form builds to a Flask template fragment. Native HTML handles validation and query encoding; the original form remains available when no build exists. The surrounding page and `/matches` are still Flask-rendered.

Checks run for chunk 1:

- `npm --prefix webapp ci --ignore-scripts` and `npm --prefix webapp run build` passed.
- `uv run --with playwright python -m webapp.check_home` passed with local Chrome, a disposable database and a mocked match fetch. The built form had an accessible Riot ID label, blocked an empty submission, and sent `Game Name#TAG` intact to `/matches` (HTTP 200).
- `uv run python -m unittest discover -s tests -q` passed (26 tests); `node tests/match_history.test.js` passed (5 checks). No live Riot lookup or visual comparison was performed.

### Chunk 2 — match history

The build renders the match-card structure; Flask fills it from the Python presentation layer and shared scoreboard, loadout and roster templates. Existing filtering and expansion scripts remain in use. No second stats implementation or live Riot requests were needed.

Passed: `npm --prefix webapp run build`, `uv run --with playwright python -m webapp.check_history` (local Chrome, synthetic cache and mocked fetch), `uv run python -m unittest discover -s tests -q` (26), and `node tests/match_history.test.js` (5). The browser covered empty/invalid searches, order and pagination, filters and summary counts, details, participant navigation, unknown values and remakes. No visual parity or live Riot check.

### Chunk 3 — profile dashboard

Built React fragments display identity, rank and champion/ally/opponent summaries from the Python dashboard context. The surrounding Flask layout and no-build fallback remain available. Passed: `npm --prefix webapp run build`, `uv run --with playwright python -m webapp.check_dashboard` (ranked, unranked, empty cache, and round-trip history navigation), `uv run python -m unittest discover -s tests -q` (26), `node tests/match_history.test.js` (5). Synthetic cache and rank only; no live profile or rank verification.

### Chunk 4 — refresh and cache controls

Built forms post to the same Flask update/reset routes; the cache and credentials never move to the browser. Passed: `npm --prefix webapp run build`, `uv run --with playwright python -m webapp.check_controls`, `uv run python -m unittest discover -s tests -q` (26), and `node tests/match_history.test.js` (5). Local Chrome verified an incremental fetch starting at the prior cached timestamp, a second match saved, both matches retained on a mocked 429, visible error and retry, and a reset returning home with all four disposable cache tables empty. The home, history and dashboard browser checks also passed against the final build. No live Riot request, production-cache reset, deployment or visual comparison was performed.

## When the user says `start`

Only a message consisting of the exact word `start` authorizes one implementation chunk. Quoting it in a planning request does not count.

1. Read this index and its last checkpoint. Check the repository, branch, upstream, working tree and pending commits. In index order, choose the first unfinished chunk whose dependencies are complete. If it has a checkpoint, reconcile it with the tree and resume at its first unfinished step. Do not ask the user to select a chunk or approve an approach. If none remain, report that and stop.
2. Implement only that chunk, run its required acceptance checks, and fix failures within scope. Use the Python behavior and the architecture below as guides. Make routine design, library and implementation decisions independently; briefly record consequential decisions and why they were made.
3. Update this index before checkpointing: record chunk and status, work saved, checks **actually run** and their outcomes, limitations, and next eligible chunk or resume step. Label synthetic fixtures, mocked services, and live verification separately. Mark **complete** only when all required checks pass. Apply the safeguards below to every commit and push.
4. Stop after the selected chunk. If a required check cannot run or pass safely, save safe progress, mark the chunk **blocked**, and record the exact blocker and retry step. Do not use spare time to start another chunk or enlarge this one.
5. Give a short, plain-English handoff: what works now; what was verified and whether the checkpoint reached GitHub; and what another `start` will do. Ask a specific question only if there is no safe way forward without user action (for example, unexpected repository changes, a credential needed through a safe channel, a charge, or an irreversible action). Do not request a general review.

## Checkpoint safeguards

- Expected destination: `purplerake/lemon`, branch `webapp`, tracking `origin/webapp`. Confirm the destination, intended branch and repository visibility before publishing; do not change visibility. Never push to `main`, another repository, or an unverified destination.
- Inspect the working tree, staged diff and outgoing commits before publishing. Stage only reviewed chunk files and their planning update. Preserve unrelated work; do not overwrite, reset, force-push, or bypass a divergence. Stop if unexpected state makes the checkpoint unsafe.
- Keep Riot credentials server-side. Exclude `.env` files, tokens, local databases, real player records, private logs and generated artifacts from commits, fixtures and handoffs. Use synthetic data and a disposable database for checks, especially reset tests.
- Report a GitHub checkpoint only after verifying that the remote branch contains the commit. If publication is blocked, distinguish saved local work from a verified remote checkpoint.

## Architecture and chunk order

Port the user interface to React under `webapp/`. Keep Riot access, SQLite and statistics on the Python side; expose only the data a view needs. The Flask routes, templates and existing Python and JavaScript tests are the behavior reference. Start with a React search form that can hand off to the existing matches page; this gives chunk 1 a usable endpoint without requiring chunk 2.

| Chunk | Depends on | Status | Scope and required acceptance checks |
| --- | --- | --- | --- |
| 1. Home search | None | Complete | Build and render the React home page. Verify the labeled search field, required empty-input handling, and submission of `Game Name#TAG` to `/matches` with the full `player_name` value (including `#`) intact. Stop at the existing matches page. |
| 2. Match history | 1 | Complete | Serve and render history from the Python presentation layer. With fixtures, verify empty and invalid searches, match order, pagination, queue filters, expandable team details, player links, and summary totals. Compare unknown values and remakes with the existing presentation tests. |
| 3. Profile dashboard | 2 | Complete | Render identity, rank and cached champion summaries. Verify navigation between dashboard and history; compare ranked, unranked and empty-cache fixtures with the Python dashboard. |
| 4. Refresh and cache controls | 3 | Complete | Connect refresh and reset. Verify successful incremental refresh, cached history on a mocked Riot failure, a visible retry/error state, and reset returning home with an empty disposable cache. |

For each chunk, run the React build and the checks covering its row. Run the existing regression suites from the repository root: `uv run python -m unittest discover -s tests -q` and `node tests/match_history.test.js`. Fixtures are sufficient for these gates; they are not evidence of live Riot access. Record the exact commands and results here rather than carrying forward an earlier run's result.

Comparison tooling checkpoint: `uv run --with playwright python -m webapp.compare --samples 3` completed for home and cached match history against both loopback servers. Identical synthetic fixture; no real cache or credential used for requests. This was a harness smoke check, not a performance verdict. At that earlier checkpoint, chunk 8 was next.

Parity follow-up: compared the two running apps with the same two synthetic matches in separate temporary databases. The initial comparison found omitted overview metrics in React; the port now matches all nine baseline statistics and the visible-card count across mixed, queue-only, result-only, empty and invalid-filter cases. A zero-duration match no longer inflates CS/min. Repeat from the repository root with `uv run --project webapp --group test python -m webapp.check_parity`. No live or visual parity claim.

Interaction follow-up: restored match-card clicks and bottom collapse with focus return, and added component-local champion image recovery. Differential browser interactions passed, as did both mocked image tests, the standalone build, 7 backend tests, five Chrome workflows and the original 26 Python + 5 JS checks. The study guide in PORTING.md maps the compared behavior to the two implementations. Remaining limits: no full visual audit or live Riot exercise.

Visual & accessibility pass: the first 40-case differential layout run flagged seven React cases (footer contrast or controls outside a 320px viewport). After fixing the history search/filters and contrast, the same matrix passed. Chrome's axe scan found no listed WCAG A/AA violations in the tested React states at 375/1440px. This is not certification or a claim of identical designs. Side-by-side synthetic screenshots live in `qa/`.

Behavior and transport audit: the same search-to-reset journey passed in Chrome, Firefox and Playwright WebKit for both apps, including preserved filters, pagination, rate-limit recovery and reset isolation. The standalone Python suite now runs the original presentation/cache assertions against the independent modules, plus transport-only mocked search, rank caching, incremental updates and failure cases. The malformed match-list test initially returned HTTP 500 or blamed the Riot ID; it now retains cached data and reports an upstream error. All 26 standalone Python tests passed. Authenticated live testing is blocked by missing credentials; unauthenticated Data Dragon version and champion-image requests succeeded.

Performance and remaining gates: three rounds of 30 samples per app/route at two cache sizes are recorded in `qa/README.md`. React reached the home/dashboard landmarks earlier; history reversed order between one and 21 cached matches. No general performance verdict. Reverified the tracked-source-only standalone build, original regressions, and a clean baseline diff. Optional credentialed smoke preflight returned skip without a request. Authenticated Riot, production deployment and physical-device/screen-reader validation are not claimed.
