import re
import sqlite3

from flask import Blueprint, abort, redirect, request, url_for
from .domain import players

actions = Blueprint("actions", __name__)


@actions.get("/players/<puuid>")
def player_matches_by_puuid(puuid):
    if not re.fullmatch(r"[A-Za-z0-9_-]{3,120}", puuid):
        abort(404)
    players.init_db()
    name = players.get_cached_player_name(puuid)
    api_key = players.get_api_key()
    if api_key:
        try:
            account = players.get_account_by_puuid(puuid, api_key)
            if account.get("puuid") == puuid:
                game_name = account.get("gameName")
                tag_line = account.get("tagLine")
                if game_name and tag_line:
                    players.update_cached_player_name(puuid, game_name, tag_line)
                    name = game_name, tag_line
        except (RuntimeError, TypeError, ValueError, sqlite3.Error):
            pass
    if not name:
        abort(404)
    return redirect(url_for("matches", player_name=f"{name[0]}#{name[1]}"))


@actions.post("/update")
def update():
    players.init_db()
    try:
        riot_id = players._canonical_riot_id(request.args.get("player_name", ""))
    except ValueError as error:
        return redirect(url_for("matches", refresh_error=players._refresh_error_code(error)))

    try:
        fetched = players.fetch_recent_games(
            riot_id,
            start_time=players.get_latest_game_time(riot_id),
        )
        players.save_to_db(fetched, riot_id)
    except (RuntimeError, ValueError) as error:
        return redirect(
            url_for(
                "matches",
                player_name=riot_id,
                refresh_error=players._refresh_error_code(error),
            )
        )
    return redirect(url_for("matches", player_name=riot_id, refreshed=1))


@actions.post("/reset")
def reset():
    players.reset_db()
    return redirect(url_for("index"))
