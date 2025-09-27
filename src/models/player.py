"""
Player data model
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any

@dataclass
class Player:
    """Represents a Fantasy Premier League player"""
    
    id: int
    first_name: str
    second_name: str
    web_name: str
    element_type: int  # 1=GK, 2=DEF, 3=MID, 4=FWD
    team: int
    now_cost: int  # Cost in tenths of a million (e.g., 100 = 10.0m)
    total_points: int
    points_per_game: float
    selected_by_percent: float
    form: float
    value_form: float
    value_season: float
    cost_change_start: int
    cost_change_event: int
    in_dreamteam: bool
    dreamteam_count: int
    transfers_in: int
    transfers_out: int
    transfers_in_event: int
    transfers_out_event: int
    goals_scored: int
    assists: int
    clean_sheets: int
    goals_conceded: int
    own_goals: int
    penalties_saved: int
    penalties_missed: int
    yellow_cards: int
    red_cards: int
    saves: int
    bonus: int
    bps: int
    influence: float
    creativity: float
    threat: float
    ict_index: float
    starts: int
    expected_goals: float
    expected_assists: float
    expected_goal_involvements: float
    expected_goals_conceded: float
    expected_goals_per_90: float
    saves_per_90: float
    expected_assists_per_90: float
    expected_goal_involvements_per_90: float
    expected_goals_conceded_per_90: float
    goals_conceded_per_90: float
    now_cost_rank: int
    now_cost_rank_type: int
    form_rank: int
    form_rank_type: int
    points_per_game_rank: int
    points_per_game_rank_type: int
    selected_rank: int
    selected_rank_type: int
    starts_per_90: float
    clean_sheets_per_90: float
    
    @property
    def full_name(self) -> str:
        """Get the player's full name"""
        return f"{self.first_name} {self.second_name}".strip()
    
    @property
    def position(self) -> str:
        """Get the player's position as a string"""
        position_map = {1: 'GK', 2: 'DEF', 3: 'MID', 4: 'FWD'}
        return position_map.get(self.element_type, 'UNKNOWN')
    
    @property
    def cost_millions(self) -> float:
        """Get the player's cost in millions"""
        return self.now_cost / 10.0
    
    @property
    def value_rating(self) -> float:
        """Calculate a simple value rating (points per million)"""
        if self.cost_millions > 0:
            return self.total_points / self.cost_millions
        return 0.0
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Player':
        """Create a Player instance from API data"""
        return cls(
            id=data.get('id', 0),
            first_name=data.get('first_name', ''),
            second_name=data.get('second_name', ''),
            web_name=data.get('web_name', ''),
            element_type=data.get('element_type', 0),
            team=data.get('team', 0),
            now_cost=data.get('now_cost', 0),
            total_points=data.get('total_points', 0),
            points_per_game=data.get('points_per_game', 0.0),
            selected_by_percent=data.get('selected_by_percent', 0.0),
            form=data.get('form', 0.0),
            value_form=data.get('value_form', 0.0),
            value_season=data.get('value_season', 0.0),
            cost_change_start=data.get('cost_change_start', 0),
            cost_change_event=data.get('cost_change_event', 0),
            in_dreamteam=data.get('in_dreamteam', False),
            dreamteam_count=data.get('dreamteam_count', 0),
            transfers_in=data.get('transfers_in', 0),
            transfers_out=data.get('transfers_out', 0),
            transfers_in_event=data.get('transfers_in_event', 0),
            transfers_out_event=data.get('transfers_out_event', 0),
            goals_scored=data.get('goals_scored', 0),
            assists=data.get('assists', 0),
            clean_sheets=data.get('clean_sheets', 0),
            goals_conceded=data.get('goals_conceded', 0),
            own_goals=data.get('own_goals', 0),
            penalties_saved=data.get('penalties_saved', 0),
            penalties_missed=data.get('penalties_missed', 0),
            yellow_cards=data.get('yellow_cards', 0),
            red_cards=data.get('red_cards', 0),
            saves=data.get('saves', 0),
            bonus=data.get('bonus', 0),
            bps=data.get('bps', 0),
            influence=data.get('influence', 0.0),
            creativity=data.get('creativity', 0.0),
            threat=data.get('threat', 0.0),
            ict_index=data.get('ict_index', 0.0),
            starts=data.get('starts', 0),
            expected_goals=data.get('expected_goals', 0.0),
            expected_assists=data.get('expected_assists', 0.0),
            expected_goal_involvements=data.get('expected_goal_involvements', 0.0),
            expected_goals_conceded=data.get('expected_goals_conceded', 0.0),
            expected_goals_per_90=data.get('expected_goals_per_90', 0.0),
            saves_per_90=data.get('saves_per_90', 0.0),
            expected_assists_per_90=data.get('expected_assists_per_90', 0.0),
            expected_goal_involvements_per_90=data.get('expected_goal_involvements_per_90', 0.0),
            expected_goals_conceded_per_90=data.get('expected_goals_conceded_per_90', 0.0),
            goals_conceded_per_90=data.get('goals_conceded_per_90', 0.0),
            now_cost_rank=data.get('now_cost_rank', 0),
            now_cost_rank_type=data.get('now_cost_rank_type', 0),
            form_rank=data.get('form_rank', 0),
            form_rank_type=data.get('form_rank_type', 0),
            points_per_game_rank=data.get('points_per_game_rank', 0),
            points_per_game_rank_type=data.get('points_per_game_rank_type', 0),
            selected_rank=data.get('selected_rank', 0),
            selected_rank_type=data.get('selected_rank_type', 0),
            starts_per_90=data.get('starts_per_90', 0.0),
            clean_sheets_per_90=data.get('clean_sheets_per_90', 0.0)
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert Player instance to dictionary"""
        return {
            'id': self.id,
            'first_name': self.first_name,
            'second_name': self.second_name,
            'web_name': self.web_name,
            'element_type': self.element_type,
            'team': self.team,
            'now_cost': self.now_cost,
            'total_points': self.total_points,
            'points_per_game': self.points_per_game,
            'selected_by_percent': self.selected_by_percent,
            'form': self.form,
            'value_form': self.value_form,
            'value_season': self.value_season,
            'cost_change_start': self.cost_change_start,
            'cost_change_event': self.cost_change_event,
            'in_dreamteam': self.in_dreamteam,
            'dreamteam_count': self.dreamteam_count,
            'transfers_in': self.transfers_in,
            'transfers_out': self.transfers_out,
            'transfers_in_event': self.transfers_in_event,
            'transfers_out_event': self.transfers_out_event,
            'goals_scored': self.goals_scored,
            'assists': self.assists,
            'clean_sheets': self.clean_sheets,
            'goals_conceded': self.goals_conceded,
            'own_goals': self.own_goals,
            'penalties_saved': self.penalties_saved,
            'penalties_missed': self.penalties_missed,
            'yellow_cards': self.yellow_cards,
            'red_cards': self.red_cards,
            'saves': self.saves,
            'bonus': self.bonus,
            'bps': self.bps,
            'influence': self.influence,
            'creativity': self.creativity,
            'threat': self.threat,
            'ict_index': self.ict_index,
            'starts': self.starts,
            'expected_goals': self.expected_goals,
            'expected_assists': self.expected_assists,
            'expected_goal_involvements': self.expected_goal_involvements,
            'expected_goals_conceded': self.expected_goals_conceded,
            'expected_goals_per_90': self.expected_goals_per_90,
            'saves_per_90': self.saves_per_90,
            'expected_assists_per_90': self.expected_assists_per_90,
            'expected_goal_involvements_per_90': self.expected_goal_involvements_per_90,
            'expected_goals_conceded_per_90': self.expected_goals_conceded_per_90,
            'goals_conceded_per_90': self.goals_conceded_per_90,
            'now_cost_rank': self.now_cost_rank,
            'now_cost_rank_type': self.now_cost_rank_type,
            'form_rank': self.form_rank,
            'form_rank_type': self.form_rank_type,
            'points_per_game_rank': self.points_per_game_rank,
            'points_per_game_rank_type': self.points_per_game_rank_type,
            'selected_rank': self.selected_rank,
            'selected_rank_type': self.selected_rank_type,
            'starts_per_90': self.starts_per_90,
            'clean_sheets_per_90': self.clean_sheets_per_90
        }
