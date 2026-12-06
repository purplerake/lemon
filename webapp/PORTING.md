# Two independent applications

The original app still starts with `./run.sh` from the repository root (port 5000). The React app is a standalone project: its frontend, Flask API, assets, dependency locks and SQLite cache all live here. No request goes through the original app. The data code under `lemon_web/domain/` was adapted from the original `4792eea` baseline to preserve behavior; changes in either project do **not** automatically propagate to the other.

## Start the React app

In `webapp/` (or a standalone copy of that directory), with Python 3.13, uv, Node and npm:

```sh
npm ci
npm run build
uv sync --locked
uv run --locked python -m lemon_web.run
```

Open `http://127.0.0.1:5001`. For live Riot data, set `LEMON_WEB_RIOT_KEY` in the server process environment or this directory's ignored `.env`. Do not put the key in JS, Git, or the original application's `.env` for this purpose. No key is needed to build or run the offline checks. The cache is `.runtime/webapp.db`; inherited `API_KEY` and `DATABASE_PATH` do not select credentials or storage for this app. A missing or partial UI build returns HTTP 503 with build instructions, not a page from the Python baseline.

## Boundaries

React renders home, history and dashboard. Flask serves the bundles, supplies JSON/escaped initial page data, and handles player lookup, update and reset. The backend calls Riot and owns the database. `GET /api/history` and `GET /api/dashboard` accept `player_name`; history also accepts `offset`. Cached history survives an upstream failure. An invalid dashboard ID returns JSON with HTTP 400, or redirects to search on the page route.

The launcher binds to loopback. This is a local app, not a hardened public deployment. Before exposing it publicly, plan for authentication/authorization of cache-changing actions, request limits, production WSGI hosting and a production credential policy.

## Offline verification

From this directory, after building, with Chrome installed:

```sh
uv sync --locked --group test
uv run --locked --group test python -m unittest lemon_web.test_history_api lemon_web.test_riot_api -q
for check in home history dashboard controls cutover; do
  uv run --locked --group test python -m lemon_web.check_"$check" || exit 1
done
```

## Optional cross-app benchmark

Only `compare.py` intentionally imports both applications. From the **repository root** run `uv run --project webapp --group test python -m webapp.compare --samples 15`. It seeds two separate temporary databases with the same synthetic match, mocks upstream data, blocks external browser requests and measures navigation to visible content across all three pages. It does not time live Riot, visual completeness or production throughput. It is not required to install, run or test the standalone app.
