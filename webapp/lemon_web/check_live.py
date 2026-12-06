"""Optional authenticated smoke. Does not print credentials, Riot IDs, responses, or match IDs."""
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from .config import get_api_key
from .domain import database, players
from .server import app


def check():
    name=os.environ.get('LEMON_WEB_SMOKE_PLAYER','').strip()
    if not get_api_key() or not name:
        print('Skipped: set LEMON_WEB_RIOT_KEY and LEMON_WEB_SMOKE_PLAYER locally. No request sent.')
        return 2
    try:
        players._canonical_riot_id(name)
    except ValueError:
        print('Skipped: the smoke player must be a valid Riot ID. No request sent.')
        return 2
    with TemporaryDirectory() as tmp, patch.object(database,'DATABASE_PATH',Path(tmp)/'smoke.db'), patch.object(players,'PAGE_SIZE',1):
        client=app.test_client()
        query={'player_name':name}
        history=client.get('/api/history',query_string=query)
        if history.status_code != 200 or history.get_json()['error']:
            print('Failed: live history lookup did not succeed. Stopped without retry.')
            return 1
        if not history.get_json()['matches']:
            print('Inconclusive: lookup succeeded, but this player had no recent matches in the configured region.')
            return 1
        dashboard=client.get('/api/dashboard',query_string=query)
        if dashboard.status_code != 200:
            print('Failed: dashboard unavailable.'); return 1
        profile=dashboard.get_json()['profile']
        if profile['profile_error'] or profile['player_rank']=='Rank unavailable':
            print('Failed: profile or rank unavailable. Stopped without retry.'); return 1
        update=client.post('/update',query_string=query)
        if update.status_code != 302 or 'refreshed=1' not in update.location:
            print('Failed: incremental refresh did not succeed.'); return 1
        print('Live history, profile/rank and incremental refresh passed using a disposable cache.')
        return 0


if __name__=='__main__':
    sys.exit(check())
