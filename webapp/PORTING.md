# Lemon web port

See the [planning index](planning/README.md) for chunk status and acceptance checks.

From the repository root, run `npm --prefix webapp ci` and `npm --prefix webapp run build` before starting Flask with `uv run python -m lemon.app`. Rebuild after editing the React views. The built home page mounts React in the browser and loads its JavaScript and CSS locally. Flask still fills build-time template fragments on the history and dashboard pages. With no build, Flask serves the original pages. No separate frontend server is required.

To repeat the browser acceptance checks from the repository root, build first, then run the following with Chrome installed:

```sh
for view in home history dashboard controls; do
  uv run --with playwright python -m webapp.check_"$view" || exit 1
done
```

These checks use synthetic data and temporary SQLite databases; they do not need a Riot key.
