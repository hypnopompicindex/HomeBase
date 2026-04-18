from common.homebase_vars import DIVISIONS_ORDER, DIVISION_MAP, TEAM_NAMES, TEAM_ABBREVIATIONS
import json
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime

class MLBNewsService:
    BASE_RSS_URL = "https://www.mlb.com/feeds/news/rss.xml"
    TEAM_RSS_URL_TEMPLATE = "https://www.mlb.com/{team_slug}/feeds/news/rss.xml"

    @classmethod
    def get_news(cls, team_slug=None):
        """
        Fetches and parses the MLB News RSS feed.
        If team_slug is provided, fetches news for that specific team.
        """
        if team_slug:
            url = cls.TEAM_RSS_URL_TEMPLATE.format(team_slug=team_slug)
        else:
            url = cls.BASE_RSS_URL

        try:
            with urllib.request.urlopen(url) as response:
                if response.status == 200:
                    xml_data = response.read()
                    return cls._parse_rss(xml_data)
                else:
                    print(f"Error: Received status code {response.status}")
                    return []
        except Exception as e:
            print(f"Error fetching RSS feed from {url}: {e}")
            return []

    @staticmethod
    def _parse_rss(xml_data):
        """
        Helper method to parse the RSS XML data.
        """
        news_items = []
        try:
            root = ET.fromstring(xml_data)
            channel = root.find("channel")
            if channel is None:
                return []

            for item in channel.findall("item"):
                pub_date_str = item.findtext("pubDate")
                pub_date = pub_date_str
                if pub_date_str:
                    try:
                        # RSS standard format: "Sun, 12 Apr 2026 20:29:00 GMT"
                        # We use %z to handle GMT or other offsets if present. 
                        # Note: %z in some Python versions might not handle "GMT" correctly if it's not "+0000"
                        # but standard RSS often uses GMT.
                        pub_date = datetime.strptime(pub_date_str, "%a, %d %b %Y %H:%M:%S %Z")
                    except ValueError:
                        try:
                            # Fallback if timezone format is slightly different
                            pub_date = datetime.strptime(pub_date_str, "%a, %d %b %Y %H:%M:%S %z")
                        except ValueError:
                            pub_date = pub_date_str

                news_items.append({
                    "title": item.findtext("title"),
                    "link": item.findtext("link"),
                    "description": item.findtext("description"),
                    "pubDate": pub_date,
                    "guid": item.findtext("guid"),
                    "image": item.find("image").get("href") if item.find("image") is not None else None,
                })
        except ET.ParseError as e:
            print(f"Error parsing XML data: {e}")
        
        return news_items

class MLBStatsService:
    BASE_URL = "https://statsapi.mlb.com/api/v1"

    @staticmethod
    def _make_request(endpoint, params=None):
        """
        Base helper to make a GET request to the MLB Stats API.
        """
        url = f"{MLBStatsService.BASE_URL}/{endpoint}"
        if params:
            query_string = urllib.parse.urlencode(params)
            url = f"{url}?{query_string}"

        try:
            with urllib.request.urlopen(url) as response:
                if response.status == 200:
                    return json.loads(response.read().decode())
                else:
                    print(f"Error: Received status code {response.status}")
                    return None
        except Exception as e:
            print(f"Error making request to {url}: {e}")
            return None

    @classmethod
    def get_standings(cls, league_id="103,104", season=None):
        """
        Retrieve standings for given leagues (default: AL and NL).
        """
        params = {
            "leagueId": league_id,
            "season": season or datetime.now().year,
            "standingsTypes": "regularSeason"
        }
        return cls._make_request("standings", params)

    @classmethod
    def get_leaderboards(cls, stat_group="hitting", stat_type="avg", season=None):
        """
        Retrieve leaderboards for a specific stat group and type.
        """
        params = {
            "statGroup": stat_group,
            "statType": stat_type,
            "season": season or datetime.now().year
        }
        return cls._make_request("stats/leaders", params)

    @classmethod
    def get_teams(cls, season=None):
        """
        Retrieve a list of all MLB teams for a given season.
        """
        params = {"sportId": 1, "season": season or datetime.now().year}
        return cls._make_request("teams", params)

    @classmethod
    def get_roster(cls, team_id, roster_type="active", season=None):
        """
        Retrieve a team's roster.
        """
        params = {
            "rosterType": roster_type,
            "season": season or datetime.now().year
        }
        return cls._make_request(f"teams/{team_id}/roster", params)

    @classmethod
    def get_player_info(cls, person_id):
        """
        Retrieve detailed information for a specific player.
        """
        return cls._make_request(f"people/{person_id}")

    @classmethod
    def get_player_full_data(cls, person_id, season=None):
        """
        Retrieve all required stats and info for a player page.
        Hydrates stats: yearByYear, projected, career, and gameLog for both hitting and pitching.
        Includes season stats for normalization and expectedStatistics for advanced metrics.
        """
        hydrate_str = "stats(group=[hitting,pitching],type=[yearByYear,projected,career,gameLog,season,expectedStatistics]"
        if season:
            hydrate_str += f",season={season}"
        hydrate_str += "),team,currentTeam"
        
        params = {"hydrate": hydrate_str}
        return cls._make_request(f"people/{person_id}", params)

    @classmethod
    def get_player_stats(cls, person_id, group="hitting", type="season", season=None):
        """
        Retrieve statistics for a specific player.
        """
        params = {
            "stats": type,
            "group": group,
            "season": season or datetime.now().year
        }
        return cls._make_request(f"people/{person_id}/stats", params)

    @classmethod
    def get_league_average_stats(cls, season=None, group="hitting"):
        """
        Calculates league average OPS for a given season by aggregating all player stats.
        """
        params = {
            "sportId": 1,
            "season": season or datetime.now().year,
            "group": group,
            "stats": "season",
            "playerPool": "all",
            "limit": 1500
        }
        data = cls._make_request("stats", params)
        if not data or not data.get("stats") or not data["stats"][0].get("splits"):
            return 0.720 # Generic fallback baseline if API fails

        splits = data["stats"][0]["splits"]
        total_hits = total_bb = total_hbp = total_ab = total_sf = total_tb = 0
        
        for split in splits:
            s = split.get("stat", {})
            total_hits += s.get("hits", 0)
            total_bb += s.get("baseOnBalls", 0)
            total_hbp += s.get("hitByPitch", 0)
            total_ab += s.get("atBats", 0)
            total_sf += s.get("sacFlies", 0)
            total_tb += s.get("totalBases", 0)

        obp_denom = (total_ab + total_bb + total_hbp + total_sf)
        obp = (total_hits + total_bb + total_hbp) / obp_denom if obp_denom > 0 else 0
        slg = total_tb / total_ab if total_ab > 0 else 0
        
        return round(obp + slg, 3)

    @classmethod
    def get_player_gamelogs(cls, person_id, season=None, group="hitting"):
        """
        Retrieve game logs for a specific player.
        """
        params = {
            "stats": "gameLog",
            "group": group,
            "season": season or datetime.now().year
        }
        return cls._make_request(f"people/{person_id}/stats", params)

    @classmethod
    def get_stat_leaders(cls, leader_categories, stat_group="hitting", season=None, limit=10):
        """
        Retrieve leaders for specific stat categories.
        """
        params = {
            "leaderCategories": leader_categories,
            "statGroup": stat_group,
            "season": season or datetime.now().year,
            "limit": limit
        }
        return cls._make_request("stats/leaders", params)

    @classmethod
    def get_schedule(cls, date=None, sport_id=1):
        """
        Retrieve the game schedule and scores for a specific date.
        """
        params = {"sportId": sport_id}
        if date:
            params["date"] = date
        return cls._make_request("schedule", params)

    @classmethod
    def get_formatted_standings(cls):
        """
        Retrieves and formats standings data for use in views.
        """
        standings_data = cls.get_standings()
        divisions_dict = {}

        if standings_data and "records" in standings_data:
            for record in standings_data["records"]:
                division_id = record.get("division", {}).get("id")
                league_id = str(record.get("league", {}).get("id"))
                division_name = record.get("division", {}).get("name", "Unknown Division")

                if division_id not in DIVISION_MAP:
                    continue

                short_division_name = DIVISION_MAP[division_id]

                teams = []
                for team_record in record.get("teamRecords", []):
                    team = team_record.get("team", {})
                    team_name = team.get("name", "")
                    full_team_name = TEAM_NAMES.get(team_name, team_name)
                    
                    # Use provided abbreviation override if it exists, else use API abbreviation
                    # The team object nested in standings records often has the team-only name in "name" field (e.g., "Yankees")
                    abbreviation = TEAM_ABBREVIATIONS.get(team_name) or team.get("abbreviation", team.get("name")[:3].upper())

                    split_records = team_record.get("records", {}).get("splitRecords", [])

                    # Helper to find specific split record
                    def get_split_pct(split_type):
                        for split in split_records:
                            if split.get("type") == split_type:
                                return split.get("pct", ".000")
                        return ".000"

                    teams.append({
                        "id": team.get("id"),
                        "name": full_team_name,
                        "abbreviation": abbreviation,
                        "wins": team_record.get("leagueRecord", {}).get("wins"),
                        "losses": team_record.get("leagueRecord", {}).get("losses"),
                        "pct": team_record.get("leagueRecord", {}).get("pct"),
                        "games_back": team_record.get("divisionGamesBack", "-"),
                        "last_ten": f"{team_record.get('records', {}).get('splitRecords', [{}])[0].get('wins', 0)}-{team_record.get('records', {}).get('splitRecords', [{}])[0].get('losses', 0)}",
                        "diff": team_record.get("runDifferential", 0),
                        "home_pct": get_split_pct("home"),
                        "away_pct": get_split_pct("away"),
                        "one_run_pct": get_split_pct("oneRun"),
                        "extra_inning_pct": get_split_pct("extraInning"),
                        "logo_url": f"https://www.mlbstatic.com/team-logos/{team.get('id')}.svg"
                    })

                divisions_dict[short_division_name] = {
                    "name": short_division_name,
                    "teams": teams,
                    "league_id": league_id,
                    "full_name": division_name
                }

        # Reorder divisions according to the mockup
        ordered_divisions = []
        for div_name in DIVISIONS_ORDER:
            if div_name in divisions_dict:
                ordered_divisions.append(divisions_dict[div_name])
            else:
                # Placeholder for missing data
                league_id = "103" if "AL" in div_name else "104"
                full_name = div_name.replace("AL", "American League").replace("NL", "National League")
                ordered_divisions.append({
                    "name": div_name, 
                    "teams": [],
                    "league_id": league_id,
                    "full_name": full_name
                })

        return ordered_divisions

class MLBStatUtils:
    @staticmethod
    def calculate_hitting_ratios(stat_data):
        """
        Calculates SO% and BB% for hitting statistics.
        SO% = strikeOuts / plateAppearances
        BB% = baseOnBalls / plateAppearances
        """
        pa = stat_data.get("plateAppearances", 0)
        so = stat_data.get("strikeOuts", 0)
        bb = stat_data.get("baseOnBalls", 0)

        so_pct = (so / pa) if pa > 0 else 0
        bb_pct = (bb / pa) if pa > 0 else 0

        return {
            "strikeOutPercentage": round(so_pct, 3),
            "walkPercentage": round(bb_pct, 3)
        }

    @staticmethod
    def calculate_pitching_ratios(stat_data):
        """
        Calculates SO% and BB% for pitching statistics.
        SO% = strikeOuts / battersFaced
        BB% = baseOnBalls / battersFaced
        """
        bf = stat_data.get("battersFaced", 0)
        so = stat_data.get("strikeOuts", 0)
        bb = stat_data.get("baseOnBalls", 0)

        so_pct = (so / bf) if bf > 0 else 0
        bb_pct = (bb / bf) if bf > 0 else 0

        return {
            "strikeOutPercentage": round(so_pct, 3),
            "walkPercentage": round(bb_pct, 3)
        }
