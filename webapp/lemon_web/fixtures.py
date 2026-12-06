"""Synthetic records for isolated tests and the optional comparison tool."""
from .domain import match_stats


def player_match(puuid, match_id, team, win, champion):
    row = {field: None for field in match_stats.PLAYER_MATCH_FIELDS}
    row.update(
        puuid=puuid,
        match_id=match_id,
        champ_name=champion,
        champ_img=f"https://example.com/{champion}.png",
        win=int(win),
        kills=8,
        assists=6,
        deaths=2,
        gold=12000,
        damage=24000,
        vision=20,
        wards_placed=8,
        wards_killed=2,
        team=team,
        position="MIDDLE",
        total_minions_killed=180,
        champ_level=16,
        kda=7.0,
    )
    for slot in range(6):
        row[f"item_{slot}"] = 3000 + slot
        row[f"item_{slot}_img"] = f"https://example.com/{3000 + slot}.png"
    row["trinket"] = 3340
    row["trinket_img"] = "https://example.com/3340.png"
    return row


def sample_data():
    return {
        "players": [
            {
                "puuid": "player-one",
                "name": "Alpha",
                "tag": "NA1",
                "level": 100,
                "name_updated_at": 2000,
            },
            {
                "puuid": "player-two",
                "name": "Beta",
                "tag": "NA1",
                "level": 90,
                "name_updated_at": 2000,
            },
        ],
        "matches": [
            {
                "match_id": "NA1_1",
                "game_duration": 1800,
                "game_creation": 1000,
                "game_start_timestamp": 1000,
                "game_end_timestamp": 1801000,
                "queue_id": 420,
            }
        ],
        "player_matches": [
            player_match("player-one", "NA1_1", 100, True, "Ahri"),
            player_match("player-two", "NA1_1", 200, False, "Lux"),
        ],
    }


def player(index, team=100, **overrides):
    return {
        "puuid": f"player-{team}-{index}",
        "name": f"Player {index}",
        "tag": "NA1",
        "team": team,
        "position": ["UTILITY", "BOTTOM", "MIDDLE", "JUNGLE", "TOP"][index],
        "win": team == 100,
        "kills": 2,
        "deaths": 1,
        "assists": 3,
        "gold": 12000,
        "damage": 10000,
        "total_minions_killed": 180,
        **overrides,
    }


def full_match(**overrides):
    players = [player(index, team) for team in (200, 100) for index in range(5)]
    return {
        "match_id": "NA1_123",
        "queue_id": 420,
        "game_duration": 1800,
        "game_end_timestamp": 1_700_000_000_000,
        "players": players,
        "main_player": players[5],
        "win": True,
        **overrides,
    }
