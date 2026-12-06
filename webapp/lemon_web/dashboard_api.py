"""Read-only dashboard projection shared by HTML bootstrap and JSON consumers."""
from .domain import players


def dashboard_model(requested):
    if not requested.strip():
        return {'error': 'missing_player'}
    try:
        riot_id = players._canonical_riot_id(requested)
    except ValueError:
        return {'error': 'invalid_player'}
    players.init_db()
    matches = players.load_from_db(riot_id)['matches']
    platform = players._platform_from_matches(matches)
    identity = players._load_identity(*players._parse_riot_id(riot_id),
                                     matches[0].get('main_player') if matches else None, platform)
    summary = players.build_dashboard_stats(matches)
    return dict(player_name=f"{identity['game_name']}#{identity['tag_line']}",
                profile=players._load_player_profile(identity, platform), stats=summary,
                last_played=players.time_ago(summary['latest_game_end']) if summary['latest_game_end'] else None)
