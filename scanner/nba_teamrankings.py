"""Fetch NBA team efficiency and possessions from TeamRankings."""

from io import StringIO

import pandas as pd
import requests

BASE = "https://www.teamrankings.com/nba/stat"

STAT_URLS = {
    "offensive_efficiency": f"{BASE}/offensive-efficiency",
    "defensive_efficiency": f"{BASE}/defensive-efficiency",
    "possessions_per_game": f"{BASE}/possessions-per-game",
}


def _find_2026_table(html):
    tables = pd.read_html(StringIO(html))

    for table in tables:
        if isinstance(table.columns, pd.MultiIndex):
            table.columns = [
                " ".join(str(x) for x in col if str(x) != "nan").strip()
                for col in table.columns
            ]

        cols = [str(c).strip() for c in table.columns]

        team_col = next(
            (c for c in cols if c.lower() == "team" or c.lower().endswith(" team")),
            None,
        )

        year_col = next(
            (c for c in cols if c == "2026" or c.endswith(" 2026")),
            None,
        )

        if team_col and year_col:
            result = {}

            for _, row in table.iterrows():
                team = str(row[team_col]).strip()
                raw = str(row[year_col]).strip().replace(",", "")

                if not team or team.lower() in {"nan", "team"} or raw in {"--", "-", "nan"}:
                    continue

                try:
                    result[team] = float(raw)
                except ValueError:
                    continue

            if result:
                return result

    raise RuntimeError("Could not find a TeamRankings NBA table with a 2026 column.")


def fetch_stat(stat_name):
    if stat_name not in STAT_URLS:
        raise ValueError(f"Unknown stat: {stat_name}")

    response = requests.get(
        STAT_URLS[stat_name],
        headers={"User-Agent": "Mozilla/5.0 (compatible; BasketballScanner/0.1)"},
        timeout=25,
    )
    response.raise_for_status()

    return _find_2026_table(response.text)


def fetch_nba_team_stats():
    datasets = {
        name: fetch_stat(name)
        for name in STAT_URLS
    }

    teams = set.intersection(*(set(data) for data in datasets.values()))

    return {
        team: {
            name: datasets[name][team]
            for name in STAT_URLS
        }
        for team in sorted(teams)
    }
