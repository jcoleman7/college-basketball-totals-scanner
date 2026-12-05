
"""Match NBA sportsbook totals to model projections."""

from scanner.nba_schedule import fetch_nba_schedule
from scanner.nba_teamrankings import fetch_nba_team_stats
from scanner.nba_mapping import nba_team_key
from scanner.nba_engine import calculate_nba_game
from scanner.odds import fetch_totals


def compare_nba_games(game_date):
    print("Fetching NBA sportsbook totals...")
    odds = fetch_totals(game_date, league="nba")

    print("Fetching NBA TeamRankings stats...")
    stats = fetch_nba_team_stats()
    available_names = stats.keys()

    eastern_dates = sorted({line["game_date"] for line in odds})
    projections = {}

    for date in eastern_dates:
        print(f"Fetching NBA schedule for {date}...")
        games = fetch_nba_schedule(date)

        for game in games:
            try:
                result = calculate_nba_game(game, stats)

                key = frozenset([
                    nba_team_key(game["away_team"]),
                    nba_team_key(game["home_team"]),
                ])

                projections[key] = result

            except (ValueError, KeyError) as error:
                print("NBA MODEL MATCH ERROR:", error)

    matched = []
    unmatched = []

    for line in odds:
        key = frozenset([
            nba_team_key(line["away_team"]),
            nba_team_key(line["home_team"]),
        ])

        projection = projections.get(key)

        if projection is None:
            unmatched.append(line)
            continue

        model_total = projection["projected_total"]
        sportsbook_total = line["total"]
        difference = abs(model_total - sportsbook_total)

        matched.append({
            "away_team": line["away_team"],
            "home_team": line["home_team"],
            "game_date": line["game_date"],
            "book": line["book"],
            "model_total": model_total,
            "sportsbook_total": sportsbook_total,
            "difference": difference,
            "direction": (
                "Model higher"
                if model_total > sportsbook_total
                else "Model lower"
            ),
            "qualifies": difference >= 10,
        })

    return matched, unmatched
