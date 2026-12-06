"""Read-only dashboard projection shared by HTML bootstrap and JSON consumers."""
from lemon import app as legacy


def dashboard_model(requested):
    if not requested.strip():
        return {'error': 'missing_player'}
    try:
        riot_id = legacy._canonical_riot_id(requested)
    except ValueError:
        return {'error': 'invalid_player'}
    legacy.init_db()
    matches = legacy.load_from_db(riot_id)['matches']
    platform = legacy._platform_from_matches(matches)
    identity = legacy._load_identity(*legacy._parse_riot_id(riot_id),
                                     matches[0].get('main_player') if matches else None, platform)
    summary = legacy.build_dashboard_stats(matches)
    return dict(player_name=f"{identity['game_name']}#{identity['tag_line']}",
                profile=legacy._load_player_profile(identity, platform), stats=summary,
                last_played=legacy.time_ago(summary['latest_game_end']) if summary['latest_game_end'] else None)
