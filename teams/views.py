from django.shortcuts import render
from homebase.services import MLBStatsService, MLBNewsService
from common.homebase_vars import STAT_LEADER_CATEGORIES

def team_detail(request, team_id):
    """
    Team detail page view that displays the team's roster, news, and leaders.
    """
    # 1. Team Info
    # We use _make_request directly as get_teams returns all teams
    team_data = MLBStatsService._make_request(f"teams/{team_id}")
    team = None
    if team_data and "teams" in team_data and team_data["teams"]:
        team = team_data["teams"][0]
    
    if not team:
        # In a real app we might return 404, but let's just handle it in template
        context = {"error": "Team not found"}
        return render(request, "team.html", context)

    # Fetch standings for the team's division
    division_id = team.get("division", {}).get("id")
    league_id = team.get("league", {}).get("id")
    standings = None
    if league_id:
        params = {"leagueId": league_id, "hydrate": "division"}
        standings_data = MLBStatsService._make_request("standings", params)
        if standings_data and "records" in standings_data:
            for record in standings_data["records"]:
                # Filter by division if it's available
                if division_id and str(record.get("division", {}).get("id")) != str(division_id):
                    continue
                
                for team_record in record.get("teamRecords", []):
                    if str(team_record.get("team", {}).get("id")) == str(team_id):
                        # Calculate rank and handle ordinal suffixes
                        rank = team_record.get("divisionRank", "-")
                        if rank != "-":
                            try:
                                r_int = int(rank)
                                if 11 <= (r_int % 100) <= 13:
                                    suffix = 'th'
                                else:
                                    suffix = {1: 'st', 2: 'nd', 3: 'rd'}.get(r_int % 10, 'th')
                                rank = f"{rank}{suffix}"
                            except (ValueError, TypeError):
                                pass

                        # Abbreviate division name
                        division_name = record.get("division", {}).get("name", "")
                        division_name = division_name.replace("National League", "NL").replace("American League", "AL")

                        # Determine Games Back or Games Ahead
                        gb = team_record.get("divisionGamesBack", "-")
                        is_first = team_record.get("divisionRank") == "1"
                        if is_first:
                            # If first place, find the games ahead (games back of the 2nd place team)
                            ga = "0.0"
                            for tr in record.get("teamRecords", []):
                                if tr.get("divisionRank") == "2":
                                    ga = tr.get("divisionGamesBack", "0.0")
                                    break
                            gb = f"{ga} GA"
                        elif gb != "-":
                            gb = f"{gb} GB"

                        standings = {
                            "rank": rank,
                            "division": division_name,
                            "wins": team_record.get("leagueRecord", {}).get("wins"),
                            "losses": team_record.get("leagueRecord", {}).get("losses"),
                            "pct": team_record.get("leagueRecord", {}).get("pct"),
                            "gb": gb
                        }
                        break
                if standings: break

    # 2. Roster Data with Season Stats
    roster_params = {
        "rosterType": "active",
        "hydrate": "person(stats(type=season,group=[hitting,pitching]))"
    }
    roster_data = MLBStatsService._make_request(f"teams/{team_id}/roster", roster_params)
    
    hitters = []
    pitchers = []
    
    if roster_data and "roster" in roster_data:
        for entry in roster_data["roster"]:
            person = entry["person"]
            pos_code = entry.get("position", {}).get("code", "0")
            is_pitcher = pos_code == "1"
            
            stats_list = person.get("stats", [])
            # Helper function to get stats
            def get_group_stats(s_list, group_name):
                for s in s_list:
                    if s.get("group", {}).get("displayName") == group_name:
                        return s.get("splits", [{}])[0].get("stat", {})
                return {}

            h_stats = get_group_stats(stats_list, "hitting")
            p_stats = get_group_stats(stats_list, "pitching")

            # Extract first and last name for sorting and formatting
            full_name = person.get("fullName", "")
            # Simple split for fallback, but API usually provides it in person
            # If not in person, we split the fullName
            first_name = person.get("firstName", "")
            last_name = person.get("lastName", "")
            bat_side = person.get("batSide", {}).get("code", "-")
            pitch_hand = person.get("pitchHand", {}).get("code", "-")
            
            if not last_name and " " in full_name:
                parts = full_name.rsplit(" ", 1)
                first_name = parts[0]
                last_name = parts[1]
            elif not last_name:
                last_name = full_name

            display_name = f"{last_name}, {first_name}" if first_name else last_name

            player_info = {
                "id": person["id"],
                "name": display_name,
                "last_name": last_name,
                "bat_side": bat_side,
                "pitch_hand": pitch_hand,
                "number": entry.get("jerseyNumber", "-"),
                "position": entry.get("position", {}).get("abbreviation", "-"),
                "headshot_url": f"https://content.mlb.com/images/headshots/current/60x60/{person['id']}@2x.png",
                "stats": p_stats if is_pitcher else h_stats
            }
            
            if is_pitcher:
                pitchers.append(player_info)
            else:
                hitters.append(player_info)

    # Sort by last name
    hitters.sort(key=lambda x: x["last_name"].lower())
    pitchers.sort(key=lambda x: x["last_name"].lower())

    # 3. Team News
    # The RSS feed uses team slug in the URL (e.g., 'yankees' for NYY)
    # The team name from API is "New York Yankees", slug is usually lowercase teamName
    team_slug = team.get("teamName", "").lower().replace(" ", "")
    news = MLBNewsService.get_news(team_slug=team_slug)[:4]

    # 4. Team Leaders
    stat_leaders = []
    for cat in STAT_LEADER_CATEGORIES:
        # Requesting with teamId parameter directly to the stats/leaders endpoint
        params = {
            "leaderCategories": cat["id"],
            "statGroup": cat["group"],
            "teamId": team_id,
            "limit": 1
        }
        data = MLBStatsService._make_request("stats/leaders", params)
        
        if data and "leagueLeaders" in data and data["leagueLeaders"]:
            leaders_data = data["leagueLeaders"][0]["leaders"]
            if leaders_data:
                leader = leaders_data[0]
                stat_leaders.append({
                    "category": cat["name"],
                    "top_leader": {
                        "player": leader["person"]["fullName"],
                        "value": leader["value"],
                        "team": leader["team"]["name"],
                        "id": leader["person"]["id"],
                        "headshot_url": f"https://content.mlb.com/images/headshots/current/60x60/{leader['person']['id']}@2x.png"
                    }
                })

    context = {
        "team": team,
        "standings": standings,
        "hitters": hitters,
        "pitchers": pitchers,
        "news": news,
        "stat_leaders": stat_leaders,
        "logo_url": f"https://www.mlbstatic.com/team-logos/{team_id}.svg"
    }
    
    return render(request, "team.html", context)
