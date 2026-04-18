from datetime import datetime, timedelta
from django.shortcuts import render
from homebase.services import MLBStatsService

def standings(request):
    """
    Standings page view that displays detailed divisional standings with split records.
    """
    ordered_divisions = MLBStatsService.get_formatted_standings()

    leagues = {
        "103": {"name": "American League", "divisions": []},
        "104": {"name": "National League", "divisions": []}
    }

    for division in ordered_divisions:
        league_id = division.get("league_id")
        if league_id in leagues:
            leagues[league_id]["divisions"].append({
                "name": division.get("name"),
                "teams": division.get("teams", [])
            })

    context = {
        "leagues": leagues.values(),
        "show_detailed_stats": True
    }
    
    return render(request, "standings.html", context)

def leaderboards(request):
    """
    Leaderboards view that displays multiple categories for hitting and pitching.
    Allows selection of a specific category to show more details.
    """
    # Categories to display
    hitting_categories = [
        {"id": "homeRuns", "name": "Home Runs"},
        {"id": "battingAverage", "name": "Batting Average"},
        {"id": "runsBattedIn", "name": "RBIs"},
        {"id": "onBasePlusSlugging", "name": "OPS"},
    ]
    pitching_categories = [
        {"id": "earnedRunAverage", "name": "ERA"},
        {"id": "strikeOuts", "name": "Strikeouts"},
        {"id": "wins", "name": "Wins"},
        {"id": "saves", "name": "Saves"},
    ]

    # Get selected category and group from request, default to hitting/homeRuns
    selected_category = request.GET.get("category", "homeRuns")
    selected_group = request.GET.get("group", "hitting")

    # Validate group and category
    all_categories = {
        "hitting": {cat["id"]: cat["name"] for cat in hitting_categories},
        "pitching": {cat["id"]: cat["name"] for cat in pitching_categories}
    }

    if selected_group not in all_categories or selected_category not in all_categories[selected_group]:
        selected_group = "hitting"
        selected_category = "homeRuns"

    # Fetch leaders for the selected category
    leaders_data = MLBStatsService.get_stat_leaders(selected_category, stat_group=selected_group, limit=25)
    
    leaders_list = []
    category_name = all_categories[selected_group][selected_category]

    if leaders_data and "leagueLeaders" in leaders_data and leaders_data["leagueLeaders"]:
        category_info = leaders_data["leagueLeaders"][0]
        for leader in category_info.get("leaders", []):
            leaders_list.append({
                "rank": leader.get("rank"),
                "player_id": leader.get("person", {}).get("id"),
                "player_name": leader.get("person", {}).get("fullName"),
                "team_name": leader.get("team", {}).get("name"),
                "team_id": leader.get("team", {}).get("id"),
                "value": leader.get("value"),
            })

    context = {
        "hitting_categories": hitting_categories,
        "pitching_categories": pitching_categories,
        "selected_category": selected_category,
        "selected_group": selected_group,
        "category_name": category_name,
        "leaders": leaders_list,
    }

    return render(request, "leaderboards.html", context)

def scores(request):
    """
    View to display the game schedule and scores for a specific date.
    Defaults to today.
    """
    date_str = request.GET.get("date")
    if not date_str:
        # Default to today
        date_obj = datetime.now()
        date_str = date_obj.strftime("%Y-%m-%d")
    else:
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            date_obj = datetime.now()
            date_str = date_obj.strftime("%Y-%m-%d")

    schedule_data = MLBStatsService.get_schedule(date=date_str)
    
    # Process schedule data
    games = []
    if "dates" in schedule_data and schedule_data["dates"]:
        games = schedule_data["dates"][0].get("games", [])

    # Calculate previous and next dates for navigation
    prev_date = (date_obj - timedelta(days=1)).strftime("%Y-%m-%d")
    next_date = (date_obj + timedelta(days=1)).strftime("%Y-%m-%d")
    
    formatted_date = date_obj.strftime("%A, %B %d, %Y")

    context = {
        "games": games,
        "current_date": date_str,
        "formatted_date": formatted_date,
        "prev_date": prev_date,
        "next_date": next_date,
        "is_today": date_str == datetime.now().strftime("%Y-%m-%d")
    }
    
    return render(request, "scores.html", context)
