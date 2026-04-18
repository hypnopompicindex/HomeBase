from datetime import datetime
from django.shortcuts import render
from homebase.services import MLBStatsService, MLBStatUtils

def player_detail(request, player_id):
    """
    Player page view that displays biographical info and several stat tables.
    """
    selected_season = request.GET.get('season') or datetime.now().year
    player_data = MLBStatsService.get_player_full_data(player_id, season=selected_season)
    
    if not player_data or not player_data.get("people"):
        return render(request, "404.html", {"message": "Player not found"}, status=404)
        
    person = player_data["people"][0]
    
    # Process Stats
    stats_list = person.get("stats", [])
    
    # Extract available seasons from yearByYear stats
    available_seasons = set()
    current_year = str(datetime.now().year)
    # Always include the current year by default
    available_seasons.add(current_year)
    
    for stat_entry in stats_list:
        if stat_entry.get("type", {}).get("displayName") == "yearByYear":
            for split in stat_entry.get("splits", []):
                if split.get("season"):
                    available_seasons.add(split["season"])
    
    available_seasons = sorted(list(available_seasons), reverse=True)
    
    # Categorize stats for easier template access
    categorized_stats = {
        "hitting": {
            "yearByYear": [],
            "projected": [],
            "career": [],
            "gameLog": [],
            "season": []
        },
        "pitching": {
            "yearByYear": [],
            "projected": [],
            "career": [],
            "gameLog": [],
            "season": []
        }
    }
    
    for stat_entry in stats_list:
        group = stat_entry.get("group", {}).get("displayName") # hitting or pitching
        stat_type = stat_entry.get("type", {}).get("displayName") # yearByYear, projected, career, gameLog, season
        
        if group in categorized_stats and stat_type in categorized_stats[group]:
            splits = stat_entry.get("splits", [])
            for split in splits:
                # Add calculated SO% and BB% to hitting stats
                if group == "hitting":
                    ratios = MLBStatUtils.calculate_hitting_ratios(split.get("stat", {}))
                    split["stat"].update(ratios)
                elif group == "pitching":
                    ratios = MLBStatUtils.calculate_pitching_ratios(split.get("stat", {}))
                    split["stat"].update(ratios)
                
                categorized_stats[group][stat_type].append(split)

    # Process Performance Trends for Hitting
    hitting_trend_data = []
    league_avg_ops = MLBStatsService.get_league_average_stats(season=selected_season, group="hitting")

    # We'll use more game logs for the trend chart than for the table display
    all_hitting_gamelogs = list(reversed(categorized_stats["hitting"]["gameLog"])) # Chronological
    
    # Calculate rolling averages and actual OPS
    for i, split in enumerate(all_hitting_gamelogs):
        try:
            game_ops = float(split["stat"].get("ops", 0))
        except (ValueError, TypeError):
            game_ops = 0
        
        # 10-game rolling window
        window = all_hitting_gamelogs[max(0, i-9):i+1]
        
        # Calculate true OPS for this window by aggregating raw stats
        w_h = sum(int(s["stat"].get("hits", 0)) for s in window)
        w_bb = sum(int(s["stat"].get("baseOnBalls", 0)) for s in window)
        w_hbp = sum(int(s["stat"].get("hitByPitch", 0)) for s in window)
        w_ab = sum(int(s["stat"].get("atBats", 0)) for s in window)
        w_sf = sum(int(s["stat"].get("sacFlies", 0)) for s in window)
        w_tb = sum(int(s["stat"].get("totalBases", 0)) for s in window)
        
        obp_denom = (w_ab + w_bb + w_hbp + w_sf)
        w_obp = (w_h + w_bb + w_hbp) / obp_denom if obp_denom > 0 else 0
        w_slg = w_tb / w_ab if w_ab > 0 else 0
        avg_ops = w_obp + w_slg
            
        hitting_trend_data.append({
            "date": split.get("date"),
            "ops": round(game_ops, 3),
            "rolling_ops": round(avg_ops, 3)
        })

    # Process Performance Trends for Pitching (oOPS)
    pitching_trend_data = []
    league_avg_oops = MLBStatsService.get_league_average_stats(season=selected_season, group="pitching")

    all_pitching_gamelogs = list(reversed(categorized_stats["pitching"]["gameLog"])) # Chronological
    
    for i, split in enumerate(all_pitching_gamelogs):
        try:
            game_oops = float(split["stat"].get("ops", 0))
        except (ValueError, TypeError):
            game_oops = 0
        
        # 10-game rolling window
        window = all_pitching_gamelogs[max(0, i-9):i+1]
        
        # Calculate true oOPS for this window by aggregating raw stats
        w_h = sum(int(s["stat"].get("hits", 0)) for s in window)
        w_bb = sum(int(s["stat"].get("baseOnBalls", 0)) for s in window)
        w_hbp = sum(int(s["stat"].get("hitByPitch", 0)) for s in window)
        w_ab = sum(int(s["stat"].get("atBats", 0)) for s in window)
        w_sf = sum(int(s["stat"].get("sacFlies", 0)) for s in window)
        w_tb = sum(int(s["stat"].get("totalBases", 0)) for s in window)
        
        obp_denom = (w_ab + w_bb + w_hbp + w_sf)
        w_obp = (w_h + w_bb + w_hbp) / obp_denom if obp_denom > 0 else 0
        w_slg = w_tb / w_ab if w_ab > 0 else 0
        avg_oops = w_obp + w_slg
            
        pitching_trend_data.append({
            "date": split.get("date"),
            "oops": round(game_oops, 3),
            "rolling_oops": round(avg_oops, 3)
        })

    # Determine if player has hitting/pitching stats for the selected season or career
    last_10_hitting_logs = categorized_stats["hitting"]["gameLog"][:10]
    last_10_pitching_logs = categorized_stats["pitching"]["gameLog"][:10]

    has_hitting = False
    has_pitching = False

    # Check for activity in the selected season first
    for split in categorized_stats["hitting"]["gameLog"]:
        if int(split.get("stat", {}).get("plateAppearances", 0)) > 0:
            has_hitting = True
            break
    
    if not has_hitting:
        # Check if there's a yearByYear entry for the selected season with stats
        for split in categorized_stats["hitting"]["yearByYear"]:
            if split.get("season") == str(selected_season) and int(split.get("stat", {}).get("plateAppearances", 0)) > 0:
                has_hitting = True
                break

    for split in categorized_stats["pitching"]["gameLog"]:
        if float(split.get("stat", {}).get("inningsPitched", 0)) > 0:
            has_pitching = True
            break

    if not has_pitching:
        for split in categorized_stats["pitching"]["yearByYear"]:
            if split.get("season") == str(selected_season) and float(split.get("stat", {}).get("inningsPitched", 0)) > 0:
                has_pitching = True
                break
    
    # If no activity in selected season, check career stats as fallback
    if not has_hitting:
        for split in categorized_stats["hitting"]["career"]:
            if int(split.get("stat", {}).get("plateAppearances", 0)) > 0:
                has_hitting = True
                break
                
    if not has_pitching:
        for split in categorized_stats["pitching"]["career"]:
            if float(split.get("stat", {}).get("inningsPitched", 0)) > 0:
                has_pitching = True
                break

    context = {
        "player": person,
        "stats": categorized_stats,
        "hitting_trend": hitting_trend_data,
        "pitching_trend": pitching_trend_data,
        "league_avg_ops": league_avg_ops,
        "league_avg_oops": league_avg_oops,
        "available_seasons": available_seasons,
        "selected_season": str(selected_season),
        "has_hitting": has_hitting,
        "has_pitching": has_pitching,
        "last_10_hitting_logs": last_10_hitting_logs,
        "last_10_pitching_logs": last_10_pitching_logs,
    }
    
    # Handle HTMX requests for partial updates
    if request.headers.get('HX-Request'):
        # Determine which chart to update based on some context (e.g., target ID or a custom header)
        target = request.headers.get('HX-Target')
        if target == 'opsPlusChartContainer':
            return render(request, "partials/hitting_trend.html", context)
        elif target == 'oopsPlusChartContainer':
            return render(request, "partials/pitching_trend.html", context)
            
    return render(request, "player.html", context)
