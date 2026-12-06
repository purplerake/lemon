# Lemon web port

See the [planning index](planning/README.md) for chunk status and acceptance checks.

From the repository root, run `npm --prefix webapp ci` and `npm --prefix webapp run build` before starting Flask with `uv run python -m lemon.app`. Rebuild after editing the React form. Flask serves its generated HTML at `/`; without a build, the original form remains available. Both submit to the existing Flask matches page.