"""
Fixture analysis engine for FPL team planning
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging

from ..models.fixture import Fixture
from ..models.team import Team
from ..models.player import Player
from ..data.fpl_api import FPLDataManager

@dataclass
class FixtureAnalysis:
    """Analysis result for a team's fixtures"""
    
    team_id: int
    team_name: str
    gameweek: int
    opponent_id: int
    opponent_name: str
    difficulty: int
    is_home: bool
    analysis_notes: List[str]
    recommendation: str  # 'STRONG', 'MODERATE', 'WEAK', 'AVOID'

@dataclass
class TeamFormAnalysis:
    """Analysis of a team's recent form"""
    
    team_id: int
    team_name: str
    recent_form: str  # Last 5 results (W/D/L)
    form_rating: float  # 0-1 scale
    goals_scored_avg: float
    goals_conceded_avg: float
    clean_sheets_recent: int
    analysis_notes: List[str]

@dataclass
class PlayerFixtureAnalysis:
    """Analysis of a player's upcoming fixtures"""
    
    player_id: int
    player_name: str
    position: str
    team_id: int
    upcoming_fixtures: List[FixtureAnalysis]
    overall_recommendation: str
    key_insights: List[str]
    expected_points_range: Tuple[float, float]  # Min, Max expected points

class FixtureAnalyzer:
    """Analyzes fixtures and provides insights for FPL team planning"""
    
    def __init__(self, fpl_manager: FPLDataManager):
        self.fpl_manager = fpl_manager
        self.logger = logging.getLogger(__name__)
        
        # Difficulty thresholds
        self.EASY_DIFFICULTY = 2
        self.MEDIUM_DIFFICULTY = 3
        self.HARD_DIFFICULTY = 4
        
        # Form analysis parameters
        self.FORM_GAMEWEEKS = 5
        self.CLEAN_SHEET_BONUS = 0.2
        self.HOME_ADVANTAGE = 0.1
    
    def analyze_team_fixtures(self, team_id: int, gameweeks: List[int]) -> List[FixtureAnalysis]:
        """Analyze fixtures for a specific team over given gameweeks"""
        fixtures = self.fpl_manager.get_fixtures_for_team(team_id, gameweeks)
        team_name = self.fpl_manager.get_team_name(team_id)
        
        analyses = []
        
        for fixture in fixtures:
            if not fixture.event:
                continue
                
            opponent_id = fixture.team_a if fixture.team_h == team_id else fixture.team_h
            opponent_name = self.fpl_manager.get_team_name(opponent_id)
            is_home = fixture.team_h == team_id
            difficulty = fixture.team_h_difficulty if is_home else fixture.team_a_difficulty
            
            analysis = FixtureAnalysis(
                team_id=team_id,
                team_name=team_name,
                gameweek=fixture.event,
                opponent_id=opponent_id,
                opponent_name=opponent_name,
                difficulty=difficulty,
                is_home=is_home,
                analysis_notes=[],
                recommendation="MODERATE"
            )
            
            # Analyze the fixture
            self._analyze_single_fixture(analysis, fixture)
            analyses.append(analysis)
        
        return analyses
    
    def _analyze_single_fixture(self, analysis: FixtureAnalysis, fixture: Fixture):
        """Analyze a single fixture and populate insights"""
        notes = []
        
        # Difficulty-based analysis
        if analysis.difficulty <= self.EASY_DIFFICULTY:
            analysis.recommendation = "STRONG"
            notes.append(f"Easy fixture against {analysis.opponent_name}")
            if analysis.is_home:
                notes.append("Home advantage adds to appeal")
        elif analysis.difficulty <= self.MEDIUM_DIFFICULTY:
            analysis.recommendation = "MODERATE"
            notes.append(f"Moderate difficulty against {analysis.opponent_name}")
        else:
            analysis.recommendation = "WEAK"
            notes.append(f"Difficult fixture against {analysis.opponent_name}")
            if not analysis.is_home:
                notes.append("Away fixture makes it even tougher")
        
        # Add home/away context
        if analysis.is_home:
            notes.append("Home fixture")
        else:
            notes.append("Away fixture")
        
        analysis.analysis_notes = notes
    
    def analyze_team_form(self, team_id: int) -> TeamFormAnalysis:
        """Analyze a team's recent form"""
        team_name = self.fpl_manager.get_team_name(team_id)
        
        # Get recent fixtures (last 5 gameweeks)
        current_gw = self.fpl_manager.get_current_gameweek()
        if not current_gw:
            current_gw = 1
        
        recent_gameweeks = list(range(max(1, current_gw - self.FORM_GAMEWEEKS), current_gw))
        recent_fixtures = self.fpl_manager.get_fixtures_for_team(team_id, recent_gameweeks)
        
        # Analyze form
        form_string = ""
        wins = 0
        draws = 0
        losses = 0
        goals_scored = 0
        goals_conceded = 0
        clean_sheets = 0
        
        for fixture in recent_fixtures:
            if not fixture.finished:
                continue
            
            if fixture.team_h == team_id:
                team_score = fixture.team_h_score or 0
                opponent_score = fixture.team_a_score or 0
            else:
                team_score = fixture.team_a_score or 0
                opponent_score = fixture.team_h_score or 0
            
            goals_scored += team_score
            goals_conceded += opponent_score
            
            if opponent_score == 0:
                clean_sheets += 1
            
            if team_score > opponent_score:
                wins += 1
                form_string += "W"
            elif team_score == opponent_score:
                draws += 1
                form_string += "D"
            else:
                losses += 1
                form_string += "L"
        
        # Calculate form rating (0-1 scale)
        total_games = len([f for f in recent_fixtures if f.finished])
        if total_games > 0:
            form_rating = (wins * 3 + draws) / (total_games * 3)
            goals_scored_avg = goals_scored / total_games
            goals_conceded_avg = goals_conceded / total_games
        else:
            form_rating = 0.5
            goals_scored_avg = 0
            goals_conceded_avg = 0
        
        # Generate analysis notes
        notes = []
        if form_rating > 0.7:
            notes.append("Excellent recent form")
        elif form_rating > 0.5:
            notes.append("Good recent form")
        elif form_rating > 0.3:
            notes.append("Mixed recent form")
        else:
            notes.append("Poor recent form")
        
        if clean_sheets > total_games * 0.4:
            notes.append("Strong defensive record recently")
        elif clean_sheets < total_games * 0.2:
            notes.append("Defensive concerns recently")
        
        if goals_scored_avg > 2:
            notes.append("High-scoring team recently")
        elif goals_scored_avg < 1:
            notes.append("Low-scoring team recently")
        
        return TeamFormAnalysis(
            team_id=team_id,
            team_name=team_name,
            recent_form=form_string,
            form_rating=form_rating,
            goals_scored_avg=goals_scored_avg,
            goals_conceded_avg=goals_conceded_avg,
            clean_sheets_recent=clean_sheets,
            analysis_notes=notes
        )
    
    def analyze_player_fixtures(self, player_id: int, gameweeks: List[int]) -> PlayerFixtureAnalysis:
        """Analyze a player's upcoming fixtures"""
        # Get player info
        bootstrap = self.fpl_manager.get_bootstrap_data()
        if not bootstrap or 'elements' not in bootstrap:
            raise ValueError("Could not fetch player data")
        
        player_data = None
        for p in bootstrap['elements']:
            if p.get('id') == player_id:
                player_data = p
                break
        
        if not player_data:
            raise ValueError(f"Player {player_id} not found")
        
        player_name = f"{player_data.get('first_name', '')} {player_data.get('second_name', '')}".strip()
        position_map = {1: 'GK', 2: 'DEF', 3: 'MID', 4: 'FWD'}
        position = position_map.get(player_data.get('element_type'), 'UNKNOWN')
        team_id = player_data.get('team')
        
        # Analyze team fixtures
        team_fixtures = self.analyze_team_fixtures(team_id, gameweeks)
        
        # Analyze team form
        team_form = self.analyze_team_form(team_id)
        
        # Generate insights
        insights = []
        strong_fixtures = [f for f in team_fixtures if f.recommendation == "STRONG"]
        weak_fixtures = [f for f in team_fixtures if f.recommendation == "WEAK"]
        
        if len(strong_fixtures) >= 3:
            insights.append(f"Excellent fixture run with {len(strong_fixtures)} easy games")
        elif len(strong_fixtures) >= 2:
            insights.append(f"Good fixture run with {len(strong_fixtures)} easy games")
        
        if len(weak_fixtures) >= 3:
            insights.append(f"Tough fixture run with {len(weak_fixtures)} difficult games")
        
        if team_form.form_rating > 0.7:
            insights.append("Team in excellent form")
        elif team_form.form_rating < 0.3:
            insights.append("Team in poor form")
        
        # Position-specific insights
        if position == 'GK' or position == 'DEF':
            if team_form.clean_sheets_recent >= 3:
                insights.append("Strong clean sheet potential")
            elif team_form.goals_conceded_avg > 2:
                insights.append("Defensive concerns")
        elif position == 'MID' or position == 'FWD':
            if team_form.goals_scored_avg > 2:
                insights.append("High attacking potential")
            elif team_form.goals_scored_avg < 1:
                insights.append("Limited attacking potential")
        
        # Overall recommendation
        if len(strong_fixtures) >= 3 and team_form.form_rating > 0.6:
            overall_rec = "STRONG"
        elif len(strong_fixtures) >= 2 and team_form.form_rating > 0.4:
            overall_rec = "MODERATE"
        elif len(weak_fixtures) >= 3 or team_form.form_rating < 0.3:
            overall_rec = "WEAK"
        else:
            overall_rec = "MODERATE"
        
        # Estimate points range (rough calculation)
        base_points = 2.0  # Base points per game
        if position == 'GK':
            base_points = 2.5
        elif position == 'DEF':
            base_points = 3.0
        elif position == 'MID':
            base_points = 2.0
        elif position == 'FWD':
            base_points = 2.5
        
        form_multiplier = 0.5 + team_form.form_rating
        fixture_multiplier = 1.0
        
        for fixture in team_fixtures:
            if fixture.recommendation == "STRONG":
                fixture_multiplier += 0.3
            elif fixture.recommendation == "WEAK":
                fixture_multiplier -= 0.2
        
        fixture_multiplier = max(0.3, min(1.5, fixture_multiplier))
        
        expected_points = base_points * form_multiplier * fixture_multiplier * len(gameweeks)
        min_points = expected_points * 0.7
        max_points = expected_points * 1.3
        
        return PlayerFixtureAnalysis(
            player_id=player_id,
            player_name=player_name,
            position=position,
            team_id=team_id,
            upcoming_fixtures=team_fixtures,
            overall_recommendation=overall_rec,
            key_insights=insights,
            expected_points_range=(min_points, max_points)
        )
    
    def find_fixture_runs(self, gameweeks: List[int], min_easy_fixtures: int = 3) -> List[Dict[str, Any]]:
        """Find teams with good fixture runs (multiple easy games)"""
        teams = self.fpl_manager.get_teams()
        good_runs = []
        
        for team in teams:
            team_id = team.get('id')
            team_name = team.get('name')
            
            fixtures = self.analyze_team_fixtures(team_id, gameweeks)
            easy_fixtures = [f for f in fixtures if f.recommendation == "STRONG"]
            
            if len(easy_fixtures) >= min_easy_fixtures:
                good_runs.append({
                    'team_id': team_id,
                    'team_name': team_name,
                    'easy_fixtures': len(easy_fixtures),
                    'total_fixtures': len(fixtures),
                    'fixture_details': easy_fixtures
                })
        
        # Sort by number of easy fixtures
        good_runs.sort(key=lambda x: x['easy_fixtures'], reverse=True)
        return good_runs
    
    def find_difficult_runs(self, gameweeks: List[int], min_hard_fixtures: int = 3) -> List[Dict[str, Any]]:
        """Find teams with difficult fixture runs (multiple hard games)"""
        teams = self.fpl_manager.get_teams()
        difficult_runs = []
        
        for team in teams:
            team_id = team.get('id')
            team_name = team.get('name')
            
            fixtures = self.analyze_team_fixtures(team_id, gameweeks)
            hard_fixtures = [f for f in fixtures if f.recommendation == "WEAK"]
            
            if len(hard_fixtures) >= min_hard_fixtures:
                difficult_runs.append({
                    'team_id': team_id,
                    'team_name': team_name,
                    'hard_fixtures': len(hard_fixtures),
                    'total_fixtures': len(fixtures),
                    'fixture_details': hard_fixtures
                })
        
        # Sort by number of hard fixtures
        difficult_runs.sort(key=lambda x: x['hard_fixtures'], reverse=True)
        return difficult_runs
