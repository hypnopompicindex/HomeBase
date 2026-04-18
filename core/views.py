from django.shortcuts import render
from homebase.services import MLBStatsService, MLBNewsService
from common.homebase_vars import DIVISIONS_ORDER, DIVISION_MAP, STAT_LEADER_CATEGORIES, TEAM_NAMES

def home(request):
    """
    Landing page view that displays simplified divisional standings,
    recent MLB news, and stat leaders.
    """
    # 1. Standings Data
    ordered_divisions = MLBStatsService.get_formatted_standings()

    # 2. News Data
    news_stories = MLBNewsService.get_news()[:4]  # Mockup shows 4 news items
    
    # 3. Stat Leaders Data: HR, OPS, SO, ERA
    stat_leaders = []
    
    for cat in STAT_LEADER_CATEGORIES:
        data = MLBStatsService.get_stat_leaders(cat["id"], stat_group=cat["group"], limit=10)
        if data and "leagueLeaders" in data and data["leagueLeaders"]:
            leaders_data = data["leagueLeaders"][0]["leaders"]
            category_leaders = []
            for leader in leaders_data[:10]:
                category_leaders.append({
                    "player": leader["person"]["fullName"],
                    "value": leader["value"],
                    "team": leader["team"]["name"],
                    "id": leader["person"]["id"],
                    "headshot_url": f"https://content.mlb.com/images/headshots/current/60x60/{leader['person']['id']}@2x.png"
                })
            
            if category_leaders:
                stat_leaders.append({
                    "category": cat["name"],
                    "top_leader": category_leaders[0],
                    "all_leaders": category_leaders
                })

    context = {
        "divisions": ordered_divisions,
        "news": news_stories,
        "stat_leaders": stat_leaders
    }
    
    return render(request, "home.html", context)

