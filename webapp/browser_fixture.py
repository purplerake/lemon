"""Local-only browser fixture for built views. Never touches the user's Riot key or cache."""
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from lemon import app, database, match_stats
from tests.test_match_stats import sample_data
from . import server


def game(number, queue=420):
    data = sample_data()
    match = data['matches'][0]
    match.update(match_id=f'NA1_{number}', queue_id=queue, game_creation=number * 1000,
                 game_end_timestamp=number * 1000 + 1800000)
    for row in data['player_matches']:
        row['match_id'] = match['match_id']
    return data


@contextmanager
def fixture():
    with (TemporaryDirectory() as tmp,
          patch.object(database, 'DATABASE_PATH', Path(tmp) / 'test.db'),
          patch.object(app, 'get_api_key', return_value=''),
          patch.object(match_stats, 'get_api_key', return_value=''),
          patch.object(app, 'fetch_recent_games', return_value={'matches': []}) as fetch,
          make_server('127.0.0.1', 0, server.app) as httpd, sync_playwright() as playwright):
        database.init_db()
        origin = f'http://127.0.0.1:{httpd.server_port}'
        browser = playwright.chromium.launch(channel='chrome')
        thread = Thread(target=httpd.serve_forever)
        thread.start()
        try:
            page = browser.new_page(base_url=origin)
            page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(origin + '/') else r.abort())
            yield page, fetch
        finally:
            browser.close()
            httpd.shutdown()
            thread.join()
