"""Final mobile/keyboard navigation and renderer isolation gate (offline)."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import urlsplit

from lemon import match_stats
from . import server
from .browser_fixture import fixture, game


def check():
    with fixture() as (page, _):
        match_stats.save_to_db(game(1), 'Alpha#NA1')
        page.set_default_timeout(5000)
        page.set_viewport_size({'width': 375, 'height': 812})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        client = server.app.test_client()
        with TemporaryDirectory() as tmp, patch.object(server, 'BUNDLES', Path(tmp)):
            (Path(tmp) / 'home.js').touch()
            for path in ['/', '/matches', '/dashboard?player_name=Alpha%23NA1']:
                res = client.get(path)
                assert res.status_code == 200 and res.headers['X-Lemon-Frontend'] == 'python-fallback'
        for path, bundle, selector in [('/', 'home', '#lemon-home h1'),
                ('/dashboard?player_name=Alpha%23NA1', 'dashboard', '#client h1'),
                ('/matches?player_name=Alpha%23NA1&queue=420', 'history', '.match-card')]:
            res = page.goto(path)
            page.locator(selector).wait_for()
            assert res.status == 200 and not res.headers.get('x-lemon-frontend')
            assert page.locator('script[src]').evaluate_all('(scripts) => scripts.map(s => new URL(s.src).pathname)') == [f'/assets/{bundle}.js']
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), path
        page.get_by_role('button', name='Expand match details').focus()
        page.keyboard.press('Enter')
        page.get_by_role('region', name='Full match scoreboard').wait_for()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.get_by_role('link', name='View dashboard').focus()
        page.keyboard.press('Enter')
        page.locator('[data-view="react-identity"]').wait_for()
        page.go_back()
        page.locator('.match-card').wait_for()
        assert urlsplit(page.url).path == '/matches' and 'queue=420' in page.url
        page.goto('/dashboard?player_name=invalid')
        assert urlsplit(page.url).path == '/' and 'Enter both' in page.get_by_role('alert').inner_text()
        page.get_by_role('searchbox').fill('Alpha#NA1')
        page.get_by_role('searchbox').press('Enter')
        page.locator('.match-card').wait_for()
        assert not errors, errors


if __name__ == '__main__':
    check()
    print('Cutover passed: isolated fallback, React deep links, mobile layout, keyboard, back and recovery.')
