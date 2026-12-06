import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lemon import app as legacy, database, match_stats
from tests.test_match_history import full_match
from tests.test_match_stats import sample_data
from .server import app


class HistoryApi(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(database, 'DATABASE_PATH', Path(tmp) / 'test.db'))
        self.enterContext(patch.object(legacy, 'get_api_key', return_value=''))
        self.fetch = self.enterContext(patch.object(legacy, 'fetch_recent_games', return_value={'matches': []}))
        self.client = app.test_client()

    def get(self, query='player_name=Alpha%23NA1'):
        response = self.client.get('/api/history?' + query)
        self.assertEqual(response.status_code, 200)
        return response.get_json()

    def test_empty_invalid_and_cached_failure(self):
        self.assertFalse(self.get('')['has_player'])
        self.assertEqual(self.get('player_name=bad')['error'], 'invalid_player')
        self.fetch.assert_not_called()
        database.init_db()
        match_stats.save_to_db(sample_data(), 'Alpha#NA1')
        self.fetch.side_effect = RuntimeError('429')
        data = self.get()
        self.assertEqual(data['error'], 'rate_limited')
        self.assertEqual(data['next_offset'], 0)
        self.assertEqual(data['summary']['wins'], 1)
        self.assertEqual(data['matches'][0]['main_player']['champ_name'], 'Ahri')

    def test_paging_remake_and_public_fields(self):
        match = full_match(remake=True, internal_field='private fixture marker')
        match['main_player']['internal_field'] = 'private fixture marker'
        with (patch.object(legacy, 'PAGE_SIZE', 1),
              patch.object(legacy, '_load_match_history', return_value=([match, full_match()], None))):
            data = self.get()
            self.assertEqual(data['next_offset'], 1)
            self.assertEqual(data['summary']['remakes'], 1)
            self.assertEqual(len(data['matches']), 1)
            self.assertNotIn('private fixture marker', str(data))
            self.assertIsNone(self.get('player_name=Alpha%23NA1&offset=1')['next_offset'])
