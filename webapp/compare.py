"""Offline, warm navigation-to-visible-content comparison; not a production load test."""
import argparse
from contextlib import ExitStack, contextmanager
from pathlib import Path
from statistics import median
from math import ceil
from tempfile import TemporaryDirectory
from threading import Thread
from time import perf_counter
from unittest.mock import patch

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from lemon import app as legacy, database, match_stats
from .lemon_web import server
from .lemon_web.fixtures import sample_data
from .lemon_web.domain import database as web_db, players, match_stats as web_stats


def local_only(origin):
    def handle(route):
        if route.request.url.startswith(origin + '/'):
            route.continue_()
        else:
            route.abort()
    return handle


@contextmanager
def paired_pages(records, *, engine='chrome', tailwind=None):
    if not server.build_ready():
        raise SystemExit('Build the webapp first: npm --prefix webapp run build')
    with ExitStack() as stack:
        tmp = Path(stack.enter_context(TemporaryDirectory()))
        # The benchmark alone imports both apps. Seed separate databases identically.
        for name, db, services, stats in [('baseline', database, legacy, match_stats),
                                          ('webapp', web_db, players, web_stats)]:
            stack.enter_context(patch.object(db, 'DATABASE_PATH', tmp / f'{name}.db'))
            stack.enter_context(patch.object(services, 'get_api_key', return_value=''))
            stack.enter_context(patch.object(services, 'fetch_recent_games', return_value={'matches': []}))
            stack.enter_context(patch.object(stats, 'get_api_key', return_value=''))
            db.init_db()
            for record in records:
                stats.save_to_db(record, 'Alpha#NA1')
        pw = stack.enter_context(sync_playwright())
        browser = pw.chromium.launch(channel='chrome') if engine == 'chrome' else getattr(pw, engine).launch()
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
            if tailwind and label == 'Python':
                page.route('https://cdn.tailwindcss.com/?plugins=forms',
                           lambda route: route.fulfill(path=tailwind, content_type='application/javascript'))
            pages[label] = page
        yield pages


def history_records(count):
    records = []
    for number in range(1, count + 1):
        record = sample_data()
        match = record['matches'][0]
        match.update(match_id=f'NA1_{number}', game_creation=number*1000,
                     game_start_timestamp=number*1000, game_end_timestamp=number*1000+1800000)
        for row in record['player_matches']:
            row['match_id'] = match['match_id']
        records.append(record)
    return records


def compare(samples, tailwind=None, games=1):
    with paired_pages(history_records(games), tailwind=tailwind) as pages:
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
            print(route.split('?')[0], ' | '.join(f'{name}: median {median(values):.1f}, p95 {sorted(values)[ceil(.95*len(values))-1]:.1f} ms' for name, values in elapsed.items()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--samples', type=int, default=7)
    parser.add_argument('--tailwind', type=Path, help='Local copy of the baseline CDN script for styled measurements')
    parser.add_argument('--games', type=int, default=1, help='Number of synthetic cached matches per app')
    args = parser.parse_args()
    if args.games < 1:
        parser.error('--games must be positive')
    count = args.samples
    if count < 1:
        parser.error('--samples must be positive')
    compare(count, args.tailwind, args.games)
