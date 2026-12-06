"""Offline integration: mock the HTTP transport only, not the Riot client, cache or services."""
import json
import os
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

import requests
from . import server
from .domain import database, riot_api


class TransportWorkflow(unittest.TestCase):
    def setUp(self):
        tmp = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(database, 'DATABASE_PATH', tmp/'test.db'))
        self.enterContext(patch.dict(os.environ, {'LEMON_WEB_RIOT_KEY': 'synthetic-only'}))
        self.enterContext(patch('requests.get', side_effect=AssertionError('unexpected network access')))
        self.failure = None
        self.bad_payload = None
        self.calls = self.enterContext(patch.object(riot_api._SESSION, 'get', side_effect=self.transport))
        self.client = server.app.test_client()
        self.query = {'player_name': 'Test Name#TAG'}

    def transport(self, url, *, headers, params, timeout):
        self.assertEqual(headers, {'X-Riot-Token':'synthetic-only'})
        self.assertNotIn('synthetic-only',url)
        self.assertGreater(timeout,0)
        endpoint = urlsplit(url)
        self.assertIn(endpoint.netloc, ['americas.api.riotgames.com','na1.api.riotgames.com'])
        response = requests.Response()
        response.status_code = 200
        if endpoint.path.endswith('/by-riot-id/Test%20Name/TAG'):
            payload = {'puuid':'fake-player','gameName':'Test Name','tagLine':'TAG'}
        elif endpoint.path.endswith('/fake-player/ids'):
            if isinstance(self.failure,Exception):
                raise self.failure
            response.status_code = self.failure or 200
            payload = (['NA1_2'] if 'startTime' in params else ['NA1_1']) if not params['start'] else []
        elif endpoint.path.endswith(('/NA1_1','/NA1_2')):
            num = int(endpoint.path[-1])
            payload = {'info': {'gameCreation':1700000000000 + num*1000,'gameEndTimestamp':1700001800000 + num*1000,
                'gameDuration':1800,'queueId':420,'gameVersion':'16.18.123','participants':[
                    {'puuid':'fake-player','riotIdGameName':'Test Name','riotIdTagline':'TAG','championName':'Ahri',
                     'kills':4,'deaths':2,'assists':6,'teamId':100,'win':True,'item0':3001,'totalMinionsKilled':150}]}}
        elif '/summoners/by-puuid/' in endpoint.path:
            payload = {'summonerLevel':70}
        elif '/entries/by-puuid/' in endpoint.path:
            payload = [{'queueType':'RANKED_SOLO_5x5','tier':'GOLD','rank':'II','leaguePoints':42,'wins':5,'losses':5}]
        else:
            self.fail('Unexpected endpoint '+endpoint.path)
        response._content = (self.bad_payload if self.bad_payload is not None and endpoint.path.endswith('/ids')
                             else json.dumps(payload).encode())
        return response

    def history(self):
        res = self.client.get('/api/history', query_string=self.query)
        self.assertEqual(res.status_code,200)
        self.assertNotIn(b'synthetic-only', res.data)
        return res.get_json()

    def test_search_rank_incremental_refresh_deduplication_reset(self):
        first = self.history()
        self.assertIsNone(first['error'])
        self.assertEqual(first['matches'][0]['main_player']['items'][0], 'https://ddragon.leagueoflegends.com/cdn/16.18.1/img/item/3001.png')
        for _ in range(2):
            profile=self.client.get('/api/dashboard', query_string=self.query).get_json()['profile']
            self.assertEqual(profile['player_rank'],'Gold II · 42 LP')
            self.assertEqual(profile['player_level'],70)
        self.assertEqual(sum('/entries/by-puuid/' in c.args[0] for c in self.calls.call_args_list),1)
        for _ in range(2):
            post=self.client.post('/update',query_string=self.query)
            self.assertIn('refreshed=1',post.location)
        self.assertIn(1700000001,[c.kwargs['params']['startTime'] for c in self.calls.call_args_list if 'startTime' in (c.kwargs['params'] or {})])
        self.assertEqual([m['match_id'] for m in self.history()['matches']],['NA1_2','NA1_1'])
        self.assertEqual(self.client.post('/reset').location,'/')
        with closing(database.connect()) as conn:
            self.assertTrue(all(conn.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]==0 for t in ('players','matches','player_matches','rank_cache')))

    def test_cached_history_survives_upstream_failures(self):
        self.history()
        for failure, expected in [(401,'invalid_key'),(403,'invalid_key'),(404,'player_not_found'),(429,'rate_limited'),
                                  (503,'request_failed'),(requests.Timeout(),'request_failed')]:
            with self.subTest(expected=expected,failure=failure):
                self.failure=failure
                res=self.history()
                self.assertEqual(res['error'],expected)
                self.assertEqual(res['matches'][0]['match_id'],'NA1_1')
                self.assertEqual(res['next_offset'],0)
        self.failure=None
        self.assertIsNone(self.history()['error'])

    def test_invalid_upstream_body_is_not_reported_as_an_invalid_player(self):
        self.history()
        for body in [b'not JSON', b'{"problem":"upstream"}', b'null']:
            with self.subTest(body=body):
                self.bad_payload=body
                result=self.history()
                self.assertEqual(result['error'], 'request_failed')
                self.assertEqual(len(result['matches']), 1)
