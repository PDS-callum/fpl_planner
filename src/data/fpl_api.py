"""
FPL API Integration Module
Handles all interactions with the Fantasy Premier League API
"""

import requests
import json
import time
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging

class FPLDataManager:
    """Manages FPL API data fetching and caching"""
    
    BASE_URL = "https://fantasy.premierleague.com/api"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'FPL Team Planner/1.0'
        })
        self.cache = {}
        self.cache_timeout = 300  # 5 minutes
        self.logger = logging.getLogger(__name__)
        
    def _make_request(self, endpoint: str) -> Optional[Dict]:
        """Make a request to the FPL API with caching"""
        url = f"{self.BASE_URL}/{endpoint}"
        
        # Check cache first
        if endpoint in self.cache:
            cached_data, timestamp = self.cache[endpoint]
            if time.time() - timestamp < self.cache_timeout:
                return cached_data
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Cache the response
            self.cache[endpoint] = (data, time.time())
            return data
            
        except requests.RequestException as e:
            self.logger.error(f"API request failed for {endpoint}: {e}")
            return None
    
    def get_bootstrap_data(self) -> Optional[Dict]:
        """Get bootstrap data containing players, teams, events, etc."""
        return self._make_request("bootstrap-static/")
    
    def get_fixtures(self) -> Optional[List[Dict]]:
        """Get all fixtures"""
        return self._make_request("fixtures/")
    
    def get_player_details(self, player_id: int) -> Optional[Dict]:
        """Get detailed information for a specific player"""
        return self._make_request(f"element-summary/{player_id}/")
    
    def get_team_details(self, team_id: int) -> Optional[Dict]:
        """Get detailed information for a specific team"""
        return self._make_request(f"teams/{team_id}/")
    
    def get_current_gameweek(self) -> Optional[int]:
        """Get the current gameweek number"""
        bootstrap = self.get_bootstrap_data()
        if bootstrap and 'events' in bootstrap:
            for event in bootstrap['events']:
                if event.get('is_current'):
                    return event.get('id')
        return None
    
    def get_players_by_position(self, position: str) -> List[Dict]:
        """Get players filtered by position (GK, DEF, MID, FWD)"""
        bootstrap = self.get_bootstrap_data()
        if not bootstrap or 'elements' not in bootstrap:
            return []
        
        position_map = {
            'GK': 1, 'DEF': 2, 'MID': 3, 'FWD': 4
        }
        
        position_id = position_map.get(position.upper())
        if not position_id:
            return []
        
        return [player for player in bootstrap['elements'] 
                if player.get('element_type') == position_id]
    
    def get_teams(self) -> List[Dict]:
        """Get all teams"""
        bootstrap = self.get_bootstrap_data()
        if not bootstrap or 'teams' not in bootstrap:
            return []
        return bootstrap['teams']
    
    def get_fixtures_for_gameweek(self, gameweek: int) -> List[Dict]:
        """Get fixtures for a specific gameweek"""
        fixtures = self.get_fixtures()
        if not fixtures:
            return []
        
        return [fixture for fixture in fixtures 
                if fixture.get('event') == gameweek]
    
    def get_fixtures_for_team(self, team_id: int, gameweeks: Optional[List[int]] = None) -> List[Dict]:
        """Get fixtures for a specific team, optionally filtered by gameweeks"""
        fixtures = self.get_fixtures()
        if not fixtures:
            return []
        
        team_fixtures = []
        for fixture in fixtures:
            if (fixture.get('team_h') == team_id or fixture.get('team_a') == team_id):
                if gameweeks is None or fixture.get('event') in gameweeks:
                    team_fixtures.append(fixture)
        
        return team_fixtures
    
    def get_player_history(self, player_id: int) -> Optional[Dict]:
        """Get player's historical performance data"""
        return self._make_request(f"element-summary/{player_id}/")
    
    def clear_cache(self):
        """Clear the API cache"""
        self.cache.clear()
        self.logger.info("API cache cleared")
    
    def get_team_name(self, team_id: int) -> str:
        """Get team name by ID"""
        teams = self.get_teams()
        for team in teams:
            if team.get('id') == team_id:
                return team.get('name', 'Unknown')
        return 'Unknown'
    
    def get_player_name(self, player_id: int) -> str:
        """Get player name by ID"""
        bootstrap = self.get_bootstrap_data()
        if not bootstrap or 'elements' not in bootstrap:
            return 'Unknown'
        
        for player in bootstrap['elements']:
            if player.get('id') == player_id:
                return f"{player.get('first_name', '')} {player.get('second_name', '')}".strip()
        return 'Unknown'
