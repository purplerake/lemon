"""Offline, warm navigation-to-visible-content comparison; not a production load test."""
import argparse
from contextlib import ExitStack
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from threading import Thread
from time import perf_counter
from unittest.mock import patch

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from lemon import app as legacy, database, match_stats
from tests.test_match_stats import sample_data
from . import server


def local_only(origin):
    def handle(route):
        if route.request.url.startswith(origin + '/'):
            route.continue_()
        else:
            route.abort()
    return handle


def compare(samples):
    if not server.build_ready():
        raise SystemExit('Build the webapp first: npm --prefix webapp run build')
    with ExitStack() as stack:
        tmp = Path(stack.enter_context(TemporaryDirectory()))
        # Both servers only read this immutable fixture during timed navigation.
        stack.enter_context(patch.object(database, 'DATABASE_PATH', tmp / 'fixture.db'))
        stack.enter_context(patch.object(legacy, 'get_api_key', return_value=''))
        stack.enter_context(patch.object(legacy, 'fetch_recent_games', return_value={'matches': []}))
        stack.enter_context(patch.object(match_stats, 'get_api_key', return_value=''))
        database.init_db()
        match_stats.save_to_db(sample_data(), 'Alpha#NA1')
        pw = stack.enter_context(sync_playwright())
        browser = pw.chromium.launch(channel='chrome')
        stack.callback(browser.close)
        pages = {}
        for label, app in [('Python', legacy.app), ('React', server.app)]:
            http = stack.enter_context(make_server('127.0.0.1', 0, app))
            thread = Thread(target=http.serve_forever)
            thread.start()
            stack.callback(thread.join)
            stack.callback(http.shutdown)
            origin = f'http://127.0.0.1:{http.server_port}'
            page = browser.new_page(base_url=origin)
            page.route('**/*', local_only(origin))
            pages[label] = page
        for route, selector in [('/', 'input[name=player_name]'), ('/matches?player_name=Alpha%23NA1', '.match-card'),
                                ('/dashboard?player_name=Alpha%23NA1', 'h1')]:
            elapsed = {name: [] for name in pages}
            for i in range(samples + 1):
                for name in (list(pages) if i % 2 == 0 else list(reversed(pages))):
                    page = pages[name]
                    start = perf_counter()
                    response = page.goto(route, wait_until='commit')
                    page.locator(selector).first.wait_for(state='visible')
                    ms = 1000 * (perf_counter() - start)
                    assert response.status == 200 and not response.headers.get('x-lemon-frontend')
                    if i:
                        elapsed[name].append(ms)
            print(route.split('?')[0], ' | '.join(f'{name}: median {median(values):.1f} ms' for name, values in elapsed.items()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--samples', type=int, default=7)
    count = parser.parse_args().samples
    if count < 1:
        parser.error('--samples must be positive')
    compare(count)
