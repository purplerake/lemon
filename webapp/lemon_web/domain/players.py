import re
import sqlite3
from datetime import UTC, datetime
from math import isfinite

from .riot_api import get_account, get_account_by_puuid, get_api_key, get_player_info
from .database import init_db, reset_db
from .league_data import QUEUE_MAP
from .match_history import prepare_match_history, summarize_matches
from .match_stats import (
    build_dashboard_stats,
    fetch_recent_games,
    get_cached_player_name,
    get_latest_game_time,
    get_patch,
    get_player_rank,
    load_from_db,
    save_to_db,
    update_cached_player_name,
)

PAGE_SIZE = 20
RIOT_MAX_MATCH_PAGE_SIZE = 100
RANK_TIERS = frozenset(
    {
        "IRON",
        "BRONZE",
        "SILVER",
        "GOLD",
        "PLATINUM",
        "EMERALD",
        "DIAMOND",
        "MASTER",
        "GRANDMASTER",
        "CHALLENGER",
    }
)


def _parse_riot_id(riot_id):
    value = (riot_id or "").strip()
    separator = "#" if "#" in value else "-"
    if separator not in value:
        raise ValueError("Use a Riot ID in the form Game Name#TAG.")
    game_name, tag_line = (part.strip() for part in value.rsplit(separator, 1))
    if not game_name or not tag_line:
        raise ValueError("Use a Riot ID in the form Game Name#TAG.")
    return game_name, tag_line


def _canonical_riot_id(riot_id):
    game_name, tag_line = _parse_riot_id(riot_id)
    return f"{game_name}#{tag_line}"


def _refresh_error_code(error):
    if isinstance(error, ValueError):
        return "invalid_player"
    status_code = getattr(error, "status_code", None)
    if status_code is None:
        match = re.search(r"\b(?:401|403|404|429)\b", str(error))
        status_code = int(match.group()) if match else None
    return {
        401: "invalid_key",
        403: "invalid_key",
        404: "player_not_found",
        429: "rate_limited",
    }.get(status_code, "request_failed")


def _platform_from_matches(matches):
    if not matches:
        return "na1"
    match_id = matches[0].get("match_id", "")
    return match_id.partition("_")[0].lower() or "na1"


def _load_identity(game_name, tag_line, cached_player=None, platform="na1"):
    identity = {
        "game_name": cached_player.get("name") if cached_player else game_name,
        "tag_line": cached_player.get("tag") if cached_player else tag_line,
        "puuid": cached_player.get("puuid") if cached_player else None,
        "player_level": cached_player.get("level") if cached_player else None,
        "profile_icon_url": None,
        "profile_error": None,
    }
    api_key = get_api_key()
    if not api_key:
        identity["profile_error"] = "request_failed"
        return identity

    try:
        if not identity["puuid"]:
            account = get_account(game_name, tag_line, api_key)
            identity.update(
                game_name=account.get("gameName") or game_name,
                tag_line=account.get("tagLine") or tag_line,
                puuid=account["puuid"],
            )
        player_info = get_player_info(identity["puuid"], api_key, platform)
        identity["player_level"] = player_info.get("summonerLevel")
        update_cached_player_name(
            identity["puuid"],
            identity["game_name"],
            identity["tag_line"],
            identity["player_level"],
        )
        profile_icon_id = player_info.get("profileIconId")
        if profile_icon_id is not None:
            identity["profile_icon_url"] = (
                "https://ddragon.leagueoflegends.com/cdn/"
                f"{get_patch()}/img/profileicon/{profile_icon_id}.png"
            )
    except (RuntimeError, KeyError, TypeError, ValueError, sqlite3.Error) as error:
        identity["profile_error"] = _refresh_error_code(error)
    return identity


def _load_player_profile(identity, platform):
    try:
        rank = get_player_rank(identity.get("puuid"), platform)
    except (RuntimeError, sqlite3.Error):
        rank = {"label": "Rank unavailable", "tier": None, "record": None}
    tier = rank.get("tier")
    return {
        "player_level": identity.get("player_level"),
        "player_rank": rank.get("label", "Rank unavailable"),
        "ranked_record": rank.get("record"),
        "profile_icon_url": identity.get("profile_icon_url"),
        "profile_error": identity.get("profile_error"),
        "rank_tier": (
            tier.lower()
            if isinstance(tier, str) and tier.upper() in RANK_TIERS
            else None
        ),
    }


def _load_match_history(riot_id, match_count):
    matches = load_from_db(riot_id)["matches"]
    refresh_error = None
    exhausted = False

    while len(matches) <= match_count and not exhausted:
        requested = min(
            match_count + 1 - len(matches),
            RIOT_MAX_MATCH_PAGE_SIZE,
        )
        try:
            fetched = fetch_recent_games(
                riot_id,
                start=len(matches),
                count=requested,
            )
            fetched_count = len(fetched["matches"])
            cached_count = len(matches)
            if fetched_count:
                matches = save_to_db(fetched, riot_id)["matches"]
            exhausted = fetched_count < requested or len(matches) <= cached_count
        except (RuntimeError, ValueError) as error:
            refresh_error = _refresh_error_code(error)
            break

    return matches, refresh_error


def time_ago(value):
    try:
        timestamp = float(value)
    except (TypeError, ValueError):
        return "unknown"
    if not isfinite(timestamp) or timestamp <= 0:
        return "unknown"

    elapsed = max(
        int(datetime.now(UTC).timestamp() - timestamp / 1000),
        0,
    )
    for ceiling, unit_seconds, unit in (
        (60, 1, "second"),
        (3600, 60, "minute"),
        (86400, 3600, "hour"),
        (604800, 86400, "day"),
        (2592000, 604800, "week"),
        (float("inf"), 2592000, "month"),
    ):
        if elapsed < ceiling:
            count = elapsed // unit_seconds
            suffix = "" if count == 1 else "s"
            return f"{count} {unit}{suffix} ago"
