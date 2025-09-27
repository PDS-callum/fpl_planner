"""
Team data model
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional

@dataclass
class Team:
    """Represents a Premier League team"""
    
    id: int
    name: str
    short_name: str
    strength: int
    strength_overall_home: int
    strength_overall_away: int
    strength_attack_home: int
    strength_attack_away: int
    strength_defence_home: int
    strength_defence_away: int
    team_division: int
    team_region: int
    code: int
    draw: int
    form: Optional[str]
    loss: int
    played: int
    points: int
    position: int
    strength_overall: int
    unavailable: bool
    win: int
    strength_attack: int
    strength_defence: int
    pulse_id: int
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Team':
        """Create a Team instance from API data"""
        return cls(
            id=data.get('id', 0),
            name=data.get('name', ''),
            short_name=data.get('short_name', ''),
            strength=data.get('strength', 0),
            strength_overall_home=data.get('strength_overall_home', 0),
            strength_overall_away=data.get('strength_overall_away', 0),
            strength_attack_home=data.get('strength_attack_home', 0),
            strength_attack_away=data.get('strength_attack_away', 0),
            strength_defence_home=data.get('strength_defence_home', 0),
            strength_defence_away=data.get('strength_defence_away', 0),
            team_division=data.get('team_division', 0),
            team_region=data.get('team_region', 0),
            code=data.get('code', 0),
            draw=data.get('draw', 0),
            form=data.get('form'),
            loss=data.get('loss', 0),
            played=data.get('played', 0),
            points=data.get('points', 0),
            position=data.get('position', 0),
            strength_overall=data.get('strength_overall', 0),
            unavailable=data.get('unavailable', False),
            win=data.get('win', 0),
            strength_attack=data.get('strength_attack', 0),
            strength_defence=data.get('strength_defence', 0),
            pulse_id=data.get('pulse_id', 0)
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert Team instance to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'short_name': self.short_name,
            'strength': self.strength,
            'strength_overall_home': self.strength_overall_home,
            'strength_overall_away': self.strength_overall_away,
            'strength_attack_home': self.strength_attack_home,
            'strength_attack_away': self.strength_attack_away,
            'strength_defence_home': self.strength_defence_home,
            'strength_defence_away': self.strength_defence_away,
            'team_division': self.team_division,
            'team_region': self.team_region,
            'code': self.code,
            'draw': self.draw,
            'form': self.form,
            'loss': self.loss,
            'played': self.played,
            'points': self.points,
            'position': self.position,
            'strength_overall': self.strength_overall,
            'unavailable': self.unavailable,
            'win': self.win,
            'strength_attack': self.strength_attack,
            'strength_defence': self.strength_defence,
            'pulse_id': self.pulse_id
        }
