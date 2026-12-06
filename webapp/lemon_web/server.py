"""Independent API and React asset server. Start with python -m lemon_web.run."""
from flask import Flask, redirect, render_template, request, send_from_directory, url_for

from .actions import actions
from .config import ROOT
from .dashboard_api import dashboard_model
from .history_api import history

BUNDLES = ROOT / 'dist'
app = Flask(__name__)
app.register_blueprint(actions)
app.add_url_rule('/api/history', view_func=history)

REQUIRED_ASSETS = ('home.js', 'home.css', 'history.js', 'dashboard.js', 'dashboard.css')


def build_ready():
    return all((BUNDLES / name).is_file() for name in REQUIRED_ASSETS)


def missing_build():
    return 'React assets are missing. From the webapp directory run npm ci and npm run build.', 503


@app.get('/')
def index():
    if build_ready():
        return render_template('home_client.html')
    return missing_build()


@app.get('/assets/<path:filename>')
def bundle(filename):
    return send_from_directory(BUNDLES, filename)


@app.get('/matches')
def matches():
    if not build_ready():
        return missing_build()
    return render_template('client.html', title='Match history', view='history', model=history())


@app.get('/api/dashboard')
def dashboard_json():
    model = dashboard_model(request.args.get('player_name', ''))
    return model, 400 if 'error' in model else 200


@app.get('/dashboard')
def dashboard():
    if not build_ready():
        return missing_build()
    model, _ = dashboard_json()
    if 'error' in model:
        query = {'search_error': 'invalid_player'} if model['error'] == 'invalid_player' else {}
        return redirect(url_for('index', **query))
    return render_template('client.html', title='Player dashboard', view='dashboard', model=model)
