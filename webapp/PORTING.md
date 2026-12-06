# Lemon web port

See the [planning index](planning/README.md) for chunk status and acceptance checks.

From the repository root, run `npm --prefix webapp ci` and `npm --prefix webapp run build` before starting Flask with `uv run python -m lemon.app`. Rebuild after editing the React views. React generates Flask template fragments for home search, match cards, dashboard identity and champion summaries, and refresh/reset controls. Flask fills them at request time and serves the original templates if the fragments are absent. No separate frontend server is required.

To repeat the browser acceptance checks from the repository root, build first, then run the following with Chrome installed:

```sh
for view in home history dashboard controls; do
  uv run --with playwright python -m webapp.check_"$view" || exit 1
done
```

These checks use synthetic data and temporary SQLite databases; they do not need a Riot key.
