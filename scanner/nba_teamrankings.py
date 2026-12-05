"""Fetch NBA team efficiency and possessions from TeamRankings."""

from io import StringIO

import pandas as pd
from playwright.sync_api import sync_playwright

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
                " ".join(
                    str(part)
                    for part in column
                    if str(part).lower() != "nan"
                ).strip()
                for column in table.columns
            ]

        columns = [str(column).strip() for column in table.columns]

        team_col = next(
            (
                column
                for column in columns
                if column.lower() == "team"
                or column.lower().endswith(" team")
            ),
            None,
        )

        year_col = next(
            (
                column
                for column in columns
                if column == "2026" or column.endswith(" 2026")
            ),
            None,
        )

        if team_col and year_col:
            result = {}

            for _, row in table.iterrows():
                team = str(row[team_col]).strip()
                raw = str(row[year_col]).strip().replace(",", "")

                if (
                    not team
                    or team.lower() in {"nan", "team"}
                    or raw.lower() in {"--", "-", "nan"}
                ):
                    continue

                try:
                    result[team] = float(raw)
                except ValueError:
                    continue

            if result:
                return result

    raise RuntimeError(
        "Could not find a TeamRankings NBA table with a 2026 column."
    )


def _fetch_stat_with_page(page, stat_name):
    page.goto(
        STAT_URLS[stat_name],
        wait_until="domcontentloaded",
        timeout=60000,
    )

    page.locator("table").first.wait_for(
        state="visible",
        timeout=30000,
    )

    return _find_2026_table(page.content())


def fetch_stat(stat_name):
    if stat_name not in STAT_URLS:
        raise ValueError(f"Unknown stat: {stat_name}")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)

        try:
            page = browser.new_page()
            return _fetch_stat_with_page(page, stat_name)
        finally:
            browser.close()


def fetch_nba_team_stats():
    datasets = {}

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)

        try:
            page = browser.new_page()

            for name in STAT_URLS:
                print(f"Fetching NBA {name}...")
                datasets[name] = _fetch_stat_with_page(page, name)

        finally:
            browser.close()

    teams = set.intersection(
        *(set(data) for data in datasets.values())
    )

    if len(teams) != 30:
        raise RuntimeError(
            f"Expected 30 NBA teams with all three stats, found {len(teams)}."
        )

    return {
        team: {
            name: datasets[name][team]
            for name in STAT_URLS
        }
        for team in sorted(teams)
    }