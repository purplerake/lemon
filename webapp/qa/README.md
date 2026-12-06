# Comparison test report — December 6, 2026

**Scope:** local comparison of the independent React app and the original `4792eea` Python app. Neither real SQLite cache was opened by these checks. No credentials or live player records are in the fixtures or screenshots.

## Visual and accessibility results

[Desktop comparison](comparison-1440.webp) · [Mobile comparison](comparison-375.webp). The sheets show cropped views from full-page screenshots; the left column is the original app. Home retains similar content; dashboard navigation, spacing, typography and grouping visibly differ. This is **not** pixel parity. The fixtures deliberately use unavailable champion images and system font fallbacks. The baseline's Tailwind script was supplied locally so its home/dashboard styling actually ran.

Inspected home, populated history, expanded scoreboard, dashboard and invalid search in both apps at 1440×900, 768×1024, 375×812 and 320×640 (40 combinations). First pass: seven React combinations flagged either out-of-viewport controls/document overflow or insufficient reset-button contrast. Fixed search/filter layout, active filter styling and contrast. Restored visible-count, end-of-history and relative-time cues. Final run: no React failures in those geometry checks. The original still overflowed by 7px at 320px on history/error views; it was not changed.

axe-core 4.14.1, WCAG 2 A/AA and 2.1 AA tags: no detected violations in the ten tested React desktop/mobile state combinations after fixes. This automated sample is not accessibility certification, an exhaustive screen-reader audit, or a physical device test.

## Behavior, data and independence

- Same search-to-reset journey in Chrome 158.0.8127.108, Playwright Firefox 159.0 and WebKit 27.2, for **both** apps. Verified required search, encoded Riot ID, filtered pagination, result selection, dashboard/back, cached results on mocked 429, retry, participant links, missing player/invalid dashboard and reset returning home. Resetting one disposable database left the other intact. WebKit is not a physical iPhone or branded Safari test.
- The direct Chrome comparison still agreed on nine visible overview statistics, result counts in five filter states, expansion, collapse focus and player navigation. The standalone home, history, dashboard, controls and cutover Chrome suites passed.
- The webapp's 26 Python tests include the baseline's presentation/cache assertions against the **new modules**, and a transport-only integration path exercising the real webapp handlers, Riot client, statistics code and SQLite. Verified request/header construction, persisted match DTO, rank cache, incremental refresh start time, no duplicate rows, and 401/403/404/429/503/timeout recovery. Invalid JSON, null or object in place of a match list previously blamed the user or returned HTTP 500; the corrected app retains cached history and reports an upstream failure.
- Clean copy of tracked `webapp/` only: locked Python install, npm install/build, baseline package unavailable, 26 Python tests, two JS image-recovery tests, five Chrome suites; no default app cache created by these tests. Original 26 Python and five JS regressions passed independently. No tracked baseline files changed.
- **Live public asset:** Data Dragon versions and the returned patch's Ahri PNG responded successfully. **Authenticated Riot:** not verified. Neither app had a configured key. The optional live smoke was executed in skip mode and made no authenticated request. No production deployment or public-service load test was attempted.

## Timing results

Local Intel macOS 26.7.3, Chrome, synthetic caches (two participants per match), 1 versus 21 matches (20 initially displayed for the latter). Per dataset: three rounds, 30 measured navigations per app per route per round; one omitted warm-up; alternating order. **1,080 timed navigations** in total. Measured from navigation start until search input, first match card or dashboard heading was visible. Playwright routing disables HTTP caching. The original's public Tailwind runtime was fulfilled locally; fonts and external icons were blocked. These numbers include browser automation, not just application CPU time. Do not interpret them as full-page load, live Riot latency or throughput. Multiple trials were on the same machine, not independent devices.

The following ranges are the **min–max of the three per-round medians** and the **min–max of the three per-round p95s** (milliseconds), not pooled percentiles.

| Cached matches | Page | Original median | React median | Original p95 | React p95 |
|---:|---|---:|---:|---:|---:|
| 1 | `/` | 114.9–143.5 | 56.8–68.8 | 126.0–232.9 | 62.8–210.1 |
| 1 | `/matches` | 57.1–77.6 | 68.7–80.0 | 90.9–242.8 | 99.7–232.1 |
| 1 | `/dashboard` | 133.4–156.1 | 64.1–81.3 | 158.1–241.1 | 109.4–152.8 |
| 21 | `/` | 120.1–150.6 | 57.0–76.4 | 137.5–232.2 | 82.2–126.6 |
| 21 | `/matches` | 116.7–140.8 | 81.4–101.7 | 149.1–230.2 | 88.4–216.6 |
| 21 | `/dashboard` | 130.6–163.7 | 67.0–79.8 | 148.2–245.7 | 89.3–101.4 |

In each paired round, React reached the home and dashboard landmarks earlier. The original reached the first card earlier with one cached match; React reached it earlier with 21. Assess representative data, deployed assets, network and device before making a general speed claim.

## Reproduce

From repository root, build `webapp` and install its locked `test` dependency group and Chrome. The following optional audit dependencies and artifacts are outside either application:

```sh
D=$(mktemp -d)
curl -fsSL 'https://cdn.tailwindcss.com?plugins=forms' -o "$D/tailwind.js"
npm install --prefix "$D/tools" --ignore-scripts axe-core@4.14.1
uv run --project webapp --group test playwright install firefox webkit
for engine in chrome firefox webkit; do
  uv run --project webapp --group test python -m webapp.check_journeys --engine "$engine" --tailwind "$D/tailwind.js" || exit 1
done
uv run --project webapp --group test python -m webapp.check_visual --output "$D/visual" --tailwind "$D/tailwind.js" --axe "$D/tools/node_modules/axe-core/axe.min.js"
for games in 1 21; do
  for round in 1 2 3; do
    uv run --project webapp --group test python -m webapp.compare --games "$games" --samples 30 --tailwind "$D/tailwind.js" || exit 1
  done
done
```

The CDN snapshot used here had SHA-256 `a90e9cc52f24b40f704ae5fd47310bd6493267c2d6f3b7cb2cc0621a48cb3811`. A different snapshot can change appearance and timing. Raw screenshots and geometry/axe results are emitted by `check_visual`; pass criteria do not depend on a stored golden image.

**Remaining live gate:** from `webapp/`, configure `LEMON_WEB_RIOT_KEY` and a consenting, active player's `LEMON_WEB_SMOKE_PLAYER` locally (Americas routing, preferably NA). Use `uv run --locked python -m lemon_web.check_live`. It uses a temporary database, requests a small history page and normal incremental refresh, and doesn't intentionally trigger rate limits. Skip or inconclusive is not a pass. Never put credentials into a report, Git or chat.
