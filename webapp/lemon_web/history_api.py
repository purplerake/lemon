"""Explicit public projection of Lemon's presentation model; never return raw cache rows."""
from flask import request
from .domain import players


def select(source, fields):
    return {field: source.get(field) for field in fields.split()}


def participant(row):
    if row is None:
        return None
    player = select(row, 'puuid display_name riot_id champ_name champ_img champ_level role_label '
                        'kills deaths assists kp kda_label damage damage_percent gold_label vision '
                        'wards_placed wards_killed total_minions_killed cs_per_min summoner_1_img '
                        'summoner_2_img keystone_img tree_2_img')
    player['items'] = [row.get(f'item_{i}_img') for i in range(6)] + [row.get('trinket_img')]
    return player


def match_card(match):
    card = select(match, 'match_id queue_id queue_name result result_label duration_label game_duration played_at')
    card['played_label'] = players.time_ago(match.get('game_end_timestamp'))
    card['main_player'] = participant(match['main_player'])
    card['teams'] = [dict(select(team, 'id name result_label kills gold'),
                          players=[participant(row) for row in team['players']]) for team in match['teams']]
    return card


def history():
    requested = request.args.get('player_name', '').strip()
    offset = max(0, request.args.get('offset', 0, type=int))
    empty = dict(player_name=requested, has_player=False, matches=[], next_offset=None,
                 error=None, summary=players.summarize_matches([]))
    if not requested:
        return empty
    try:
        riot_id = players._canonical_riot_id(requested)
    except ValueError:
        return dict(empty, error='invalid_player')
    players.init_db()
    limit = players.PAGE_SIZE + offset
    found, error = players._load_match_history(riot_id, limit)
    identity = players._load_identity(*players._parse_riot_id(riot_id),
                                     found[0].get('main_player') if found else None,
                                     players._platform_from_matches(found))
    name = f"{identity['game_name']}#{identity['tag_line']}"
    displayed = players.prepare_match_history(found[:limit], players.QUEUE_MAP)
    for match in displayed:
        row = match['main_player']
        if row and (not identity.get('puuid') or row.get('puuid') == identity['puuid']):
            row.update(display_name=identity['game_name'], riot_id=name)
    return dict(player_name=name, has_player=True, profile_icon_url=identity.get('profile_icon_url'),
                matches=[match_card(match) for match in displayed], summary=players.summarize_matches(displayed),
                error=error, next_offset=offset if error else limit if len(found) > limit else None)
