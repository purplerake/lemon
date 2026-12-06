"""Web UI adapter. Launch via python -m webapp.run in its own process."""
from pathlib import Path

from flask import render_template, request, send_from_directory
from lemon import app as legacy

from .history_api import history

ROOT = Path(__file__).resolve().parent
BUNDLES = ROOT / 'dist'
app = legacy.LemonApp(__name__, static_folder=legacy.app.static_folder, static_url_path='/static')
app.add_url_rule('/api/history', view_func=history)
app.jinja_env.filters['timeago'] = legacy.time_ago


@app.get('/')
def index():
    if all((BUNDLES / name).is_file() for name in ('home.js', 'home.css')):
        return render_template('home_client.html')
    return render_template('home.html', search_error=request.args.get('search_error'))


@app.get('/assets/<path:filename>')
def bundle(filename):
    return send_from_directory(BUNDLES, filename)


# Reuse the baseline data workflows, not its Flask instance or template paths.
for path, endpoint, method in [
    ('/dashboard', 'dashboard', 'GET'),
    ('/players/<puuid>', 'player_matches_by_puuid', 'GET'),
    ('/update', 'update', 'POST'), ('/reset', 'reset', 'POST'),
]:
    app.add_url_rule(path, endpoint, getattr(legacy, endpoint), methods=[method])


@app.get('/matches')
def matches():
    if not (BUNDLES / 'history.js').is_file():
        return legacy.matches()
    return render_template('client.html', title='Match history', view='history', model=history())
