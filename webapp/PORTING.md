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
