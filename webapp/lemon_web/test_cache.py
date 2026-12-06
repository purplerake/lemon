"""Baseline cache/statistics assertions, run against this app's own database and services."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from .domain import database, match_stats
from .fixtures import sample_data


class StatsTests(unittest.TestCase):
    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.database_patch = patch.object(
            database,
            "DATABASE_PATH",
            Path(self.temp_directory.name) / "test.db",
        )
        self.database_patch.start()
        database.init_db()

    def tearDown(self):
        self.database_patch.stop()
        self.temp_directory.cleanup()

    def test_save_and_load_match_history_without_pandas(self):
        result = match_stats.save_to_db(sample_data(), "Alpha#NA1")

        self.assertEqual(len(result["matches"]), 1)
        match = result["matches"][0]
        self.assertEqual(match["main_player"]["puuid"], "player-one")
        self.assertTrue(match["win"])
        self.assertEqual(len(match["players"]), 2)
        self.assertEqual(match_stats.get_latest_game_time("Alpha#NA1"), 1000)

    def test_player_names_update_case_insensitively(self):
        match_stats.save_to_db(sample_data(), "Alpha#NA1")
        match_stats.update_cached_player_name(
            "player-one",
            "Current Name",
            "LIVE",
            200,
        )

        self.assertEqual(
            match_stats.get_cached_player_name("player-one"),
            ("Current Name", "LIVE"),
        )
        loaded = match_stats.load_from_db("current name#live")
        self.assertEqual(len(loaded["matches"]), 1)

    def test_rank_is_cached_and_formatted(self):
        entries = [
            {
                "queueType": "RANKED_SOLO_5x5",
                "tier": "DIAMOND",
                "rank": "II",
                "leaguePoints": 74,
                "wins": 55,
                "losses": 45,
            }
        ]
        with (
            patch.object(match_stats, "get_api_key", return_value="key"),
            patch.object(match_stats, "get_ranked_stats", return_value=entries) as fetch,
        ):
            first = match_stats.get_player_rank("player-one")
            second = match_stats.get_player_rank("player-one")

        self.assertEqual(first["label"], "Diamond II · 74 LP")
        self.assertEqual(first["record"], "55W 45L · 55%")
        self.assertEqual(second, first)
        fetch.assert_called_once()

    def test_dashboard_summary_uses_cached_matches(self):
        matches = match_stats.save_to_db(sample_data(), "Alpha#NA1")["matches"]
        summary = match_stats.build_dashboard_stats(matches)

        self.assertEqual(summary["games"], 1)
        self.assertEqual(summary["wins"], 1)
        self.assertEqual(summary["top_champion"]["champ_name"], "Ahri")

    def test_reset_clears_runtime_data(self):
        match_stats.save_to_db(sample_data(), "Alpha#NA1")
        database.reset_db()

        self.assertEqual(match_stats.load_from_db("Alpha#NA1"), {"matches": []})


if __name__ == "__main__":
    unittest.main()
