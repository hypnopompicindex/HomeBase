from homebase.services import MLBStatsService

def navbar_teams(request):
    """
    Returns the formatted standings (divisions and teams) for the navbar dropdown.
    """
    divisions = MLBStatsService.get_formatted_standings()
    
    # Reorder for "East to West" requirement
    # DIVISIONS_ORDER is [AL East, AL Central, AL West, NL East, NL Central, NL West]
    # We want [AL East, AL Central, AL West, NL East, NL Central, NL West]
    al_divisions = [d for d in divisions if d['name'].startswith('AL')]
    nl_divisions = [d for d in divisions if d['name'].startswith('NL')]
    
    reordered_divisions = al_divisions + nl_divisions
    
    return {'navbar_divisions': reordered_divisions}
