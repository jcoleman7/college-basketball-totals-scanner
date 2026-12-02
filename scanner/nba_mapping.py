"""Normalize ESPN NBA team names to TeamRankings names."""

import re


ALIASES = {
    "atlanta hawks": "Atlanta",
    "boston celtics": "Boston",
    "brooklyn nets": "Brooklyn",
    "charlotte hornets": "Charlotte",
    "chicago bulls": "Chicago",
    "cleveland cavaliers": "Cleveland",
    "dallas mavericks": "Dallas",
    "denver nuggets": "Denver",
    "detroit pistons": "Detroit",
    "golden state warriors": "Golden State",
    "golden state": "Golden State",
    "houston rockets": "Houston",
    "indiana pacers": "Indiana",
    "la clippers": "LA Clippers",
    "los angeles clippers": "LA Clippers",
    "la lakers": "LA Lakers",
    "los angeles lakers": "LA Lakers",
    "memphis grizzlies": "Memphis",
    "miami heat": "Miami",
    "milwaukee bucks": "Milwaukee",
    "minnesota timberwolves": "Minnesota",
    "minnesota": "Minnesota",
    "new orleans pelicans": "New Orleans",
    "new york knicks": "New York",
    "oklahoma city thunder": "Okla City",
    "orlando magic": "Orlando",
    "philadelphia 76ers": "Philadelphia",
    "phoenix suns": "Phoenix",
    "portland trail blazers": "Portland",
    "sacramento kings": "Sacramento",
    "san antonio spurs": "San Antonio",
    "toronto raptors": "Toronto",
    "utah jazz": "Utah",
    "utah": "Utah",
    "washington wizards": "Washington",
}


def nba_team_key(name):
    """Return the TeamRankings name for an NBA team."""

    key = re.sub(r"\s+", " ", name.strip().lower())

    if key in ALIASES:
        return ALIASES[key]

    # Accept exact TeamRankings names, ignoring capitalization.
    for team in [
        "Atlanta", "Boston", "Brooklyn", "Charlotte", "Chicago",
        "Cleveland", "Dallas", "Denver", "Detroit", "Golden State",
        "Houston", "Indiana", "LA Clippers", "LA Lakers", "Memphis",
        "Miami", "Milwaukee", "Minnesota", "New Orleans", "New York",
        "Okla City", "Orlando", "Philadelphia", "Phoenix", "Portland",
        "Sacramento", "San Antonio", "Toronto", "Utah", "Washington",
    ]:
        if key == team.lower():
            return team

    raise ValueError(f"Unrecognized NBA team name: {name}")