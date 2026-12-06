"""Run after building: uv run --with playwright python -m lemon_web.check_controls"""
from contextlib import closing
from urllib.parse import urlsplit

from .domain import database, match_stats
from .domain.riot_api import RiotAPIError
from .browser_fixture import fixture, game


def check():
    with fixture() as (page, fetch):
        match_stats.save_to_db(game(1), 'Alpha#NA1')
        page.goto('/matches?player_name=Alpha%23NA1')
        cards = page.locator('[data-view="react-match-card"]')
        update = page.locator('[data-view="react-update"] button')
        latest = match_stats.get_latest_game_time('Alpha#NA1')
        fetch.side_effect = lambda *a, **kw: game(2) if 'start_time' in kw else {'matches': []}
        update.click()
        fetch.assert_any_call('Alpha#NA1', start_time=latest)
        cards.nth(1).wait_for()
        assert cards.count() == 2 and 'up to date' in page.locator('.notice-success').inner_text()
        fetch.side_effect = RiotAPIError('fixture', status_code=429)
        update.click()
        assert 'too many requests' in page.get_by_role('alert').inner_text()
        assert cards.count() == 2
        fetch.side_effect = None
        page.get_by_role('link', name='Retry loading matches').click()
        cards.nth(1).wait_for()
        assert cards.count() == 2 and page.get_by_role('alert').count() == 0
        page.locator('[data-view="react-reset"] button').click()
        page.get_by_role('searchbox', name='Riot ID').wait_for(state='visible')
        assert urlsplit(page.url).path == '/'
        with closing(database.connect()) as connection:
            for table in ('players', 'matches', 'player_matches', 'rank_cache'):
                assert connection.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0] == 0


if __name__ == '__main__':
    check()
    print('Built refresh, retry and reset passed (disposable cache, mocked Riot).')
