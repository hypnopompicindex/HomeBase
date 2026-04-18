# MLB Division Order for Standings
DIVISIONS_ORDER = [
    "AL East", "AL Central", "AL West",
    "NL East", "NL Central", "NL West"
]

# Map division IDs from MLB Stats API to display names
DIVISION_MAP = {
    201: "AL East", 
    202: "AL Central", 
    200: "AL West",
    204: "NL East", 
    205: "NL Central", 
    203: "NL West"
}

# Stat Leader Categories
STAT_LEADER_CATEGORIES = [
    {"name": "Home Runs", "id": "homeRuns", "group": "hitting"},
    {"name": "OPS", "id": "onBasePlusSlugging", "group": "hitting"},
    {"name": "Strikeouts", "id": "strikeOuts", "group": "pitching"},
    {"name": "ERA", "id": "earnedRunAverage", "group": "pitching"},
]

# Map team names to full City + Team Name
TEAM_NAMES = {
    "Diamondbacks": "Arizona Diamondbacks",
    "Braves": "Atlanta Braves",
    "Orioles": "Baltimore Orioles",
    "Red Sox": "Boston Red Sox",
    "White Sox": "Chicago White Sox",
    "Cubs": "Chicago Cubs",
    "Reds": "Cincinnati Reds",
    "Guardians": "Cleveland Guardians",
    "Rockies": "Colorado Rockies",
    "Tigers": "Detroit Tigers",
    "Astros": "Houston Astros",
    "Royals": "Kansas City Royals",
    "Angels": "Los Angeles Angels",
    "Dodgers": "Los Angeles Dodgers",
    "Marlins": "Miami Marlins",
    "Brewers": "Milwaukee Brewers",
    "Twins": "Minnesota Twins",
    "Mets": "New York Mets",
    "Yankees": "New York Yankees",
    "Athletics": "Athletics",
    "Phillies": "Philadelphia Phillies",
    "Pirates": "Pittsburgh Pirates",
    "Padres": "San Diego Padres",
    "Giants": "San Francisco Giants",
    "Mariners": "Seattle Mariners",
    "Cardinals": "St. Louis Cardinals",
    "Rays": "Tampa Bay Rays",
    "Rangers": "Texas Rangers",
    "Blue Jays": "Toronto Blue Jays",
    "Nationals": "Washington Nationals"
}

# Specific team abbreviation overrides
TEAM_ABBREVIATIONS = {
    "Diamondbacks": "ARI",
    "Braves": "ATL",
    "Orioles": "BAL",
    "Red Sox": "BOS",
    "White Sox": "CWS",
    "Cubs": "CHI",
    "Reds": "CIN",
    "Guardians": "CLE",
    "Rockies": "COL",
    "Tigers": "DET",
    "Astros": "HOU",
    "Royals": "KC",
    "Angels": "LAA",
    "Dodgers": "LAD",
    "Marlins": "MIA",
    "Brewers": "MIL",
    "Twins": "MIN",
    "Mets": "NYM",
    "Yankees": "NYY",
    "Athletics": "ATH",
    "Phillies": "PHI",
    "Pirates": "PIT",
    "Padres": "SD",
    "Giants": "SF",
    "Mariners": "SEA",
    "Cardinals": "SL",
    "Rays": "TB",
    "Rangers": "TEX",
    "Blue Jays": "TOR",
    "Nationals": "WSH"
}
