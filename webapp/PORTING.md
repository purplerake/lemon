# Run the two apps side by side

From the repository root, use two terminals:

```sh
# Terminal 1: original Python app, unchanged, http://127.0.0.1:5000
./run.sh
```

```sh
# Terminal 2: React comparison app, http://127.0.0.1:5001
npm --prefix webapp ci
npm --prefix webapp run build
uv run python -m webapp.run
```

The original needs no Node install. The comparison build writes only under `webapp/`; the launcher uses `webapp/.runtime/webapp.db`, not `lemon/lemon.db`, even if `DATABASE_PATH` was set for the original. Use the launcher rather than `flask --app webapp.server run`: the launcher sets up the isolated process. Both apps reuse the original Python Riot/statistics code and its server-side key configuration. Do not reset a real cache for a comparison.

Baseline: commit `4792eea`. `git diff --exit-code 4792eea -- . ':!webapp'` should produce no differences. See [planning](planning/README.md) for migration status and checks.

`GET /api/history?player_name=Game%20Name%23TAG&offset=0` is available on the comparison server only. It returns the display name, `has_player`, ordered match cards (queue/result, main player and team rosters), `summary`, `error`, and `next_offset`. A null offset means end of history; on an upstream failure, cached cards remain available and the offset is retained for retry. Invalid and empty searches have no cards. `uv run python -m unittest webapp.test_history_api` checks this contract offline.

## Compare navigation performance offline

After building, run `uv run --with playwright python -m webapp.compare --samples 15` from the root with Chrome installed. The runner starts both apps on ephemeral loopback ports, seeds one disposable cache with the same synthetic match, mocks Riot, and blocks external browser requests. It measures navigation until the search input or first match card becomes visible, skips one warm-up per page, alternates order, and prints per-app medians. Browser routing disables HTTP caching; this is not a warm browser-cache, visual-completeness, live API or production throughput benchmark. Use the same machine and repeat runs before drawing conclusions.
