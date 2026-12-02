"""Fetch NBA games from ESPN."""

import requests

BASE_URL = (
    "https://site.api.espn.com/apis/site/v2/"
    "sports/basketball/nba/scoreboard"
)


def fetch_nba_schedule(game_date):
    """Return NBA games for YYYYMMDD or YYYY-MM-DD."""

    game_date = game_date.replace("-", "")

    response = requests.get(
        BASE_URL,
        params={"dates": game_date},
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=30,
    )
    response.raise_for_status()

    events = response.json().get("events", [])
    games = []

    for event in events:
        competitors = (
            event.get("competitions", [{}])[0]
            .get("competitors", [])
        )

        away = next(
            (team for team in competitors
             if team.get("homeAway") == "away"),
            None,
        )
        home = next(
            (team for team in competitors
             if team.get("homeAway") == "home"),
            None,
        )

        if not away or not home:
            continue

        games.append({
            "away_team": away["team"]["displayName"],
            "home_team": home["team"]["displayName"],
            "game_date": game_date,
            "id": event.get("id"),
            "status": event.get("status", {}).get("type", {}).get("name"),
        })

    return games
