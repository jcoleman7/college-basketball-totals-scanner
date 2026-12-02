"""NBA game total projection engine."""

from scanner.nba_teamrankings import fetch_nba_team_stats
from scanner.nba_mapping import nba_team_key


def calculate_nba_game(game, stats):
    """Project a game total using the scanner's team-score formula."""

    away_name = nba_team_key(game["away_team"])
    home_name = nba_team_key(game["home_team"])

    away = stats[away_name]
    home = stats[home_name]

    away_score = (
        away["offensive_efficiency"] * away["possessions_per_game"]
        + away["defensive_efficiency"] * away["possessions_per_game"]
    )

    home_score = (
        home["offensive_efficiency"] * home["possessions_per_game"]
        + home["defensive_efficiency"] * home["possessions_per_game"]
    )

    projected_total = (away_score + home_score) / 2

    return {
        "projected_total": projected_total,
        "away_team": game["away_team"],
        "home_team": game["home_team"],
    }


def get_nba_stats():
    """Fetch current NBA team stats."""
    return fetch_nba_team_stats()
