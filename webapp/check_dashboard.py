"""Run after building: uv run --with playwright python -m webapp.check_dashboard"""
from unittest.mock import patch

from lemon import app, match_stats
from .browser_fixture import fixture, game


def check():
    with fixture() as (page, _):
        url = '/dashboard?player_name=Alpha%23NA1'
        page.goto(url)
        identity = page.locator('[data-view="react-identity"]')
        assert identity.locator('h1').inner_text() == 'Alpha#NA1'
        assert 'unranked' in identity.inner_text().lower()
        assert page.get_by_role('heading', name='Load match history first').is_visible()
        match_stats.save_to_db(game(1), 'Alpha#NA1')
        rank = match_stats._rank_summary([dict(queueType='RANKED_SOLO_5x5', tier='DIAMOND',
            rank='II', leaguePoints=74, wins=55, losses=45)])
        with patch.object(app, 'get_player_rank', return_value=rank):
            page.goto('/matches?player_name=Alpha%23NA1')
            page.get_by_role('link', name='View dashboard').click()
            assert rank['label'].lower() in identity.inner_text().lower()
            assert rank['record'].lower() in identity.inner_text().lower()
            assert identity.locator('img').get_attribute('src') == '/static/rank_icons/diamond.png'
            groups = page.locator('[data-view="react-champions"] article')
            assert 'Ahri' in groups.nth(0).inner_text() and '100.0%' in groups.nth(0).inner_text()
            assert 'Lux' in groups.nth(2).inner_text()
            page.get_by_role('link', name='View matches').click()
            assert page.locator('[data-view="react-match-card"]').count() == 1


if __name__ == '__main__':
    check()
    print('Built dashboard passed (local Chrome, synthetic cache and rank).')
