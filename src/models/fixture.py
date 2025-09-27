"""
Fixture data model
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime

@dataclass
class Fixture:
    """Represents a Premier League fixture"""
    
    id: int
    code: int
    event: Optional[int]  # Gameweek
    finished: bool
    finished_provisional: bool
    kickoff_time: Optional[str]
    minutes: int
    provisional_start_time: bool
    started: bool
    team_a: int
    team_a_score: Optional[int]
    team_h: int
    team_h_score: Optional[int]
    team_a_difficulty: int
    team_h_difficulty: int
    pulse_id: int
    
    @property
    def is_home_team(self, team_id: int) -> bool:
        """Check if a team is playing at home"""
        return self.team_h == team_id
    
    @property
    def opponent_team(self, team_id: int) -> int:
        """Get the opponent team ID"""
        if self.team_h == team_id:
            return self.team_a
        elif self.team_a == team_id:
            return self.team_h
        return 0
    
    @property
    def difficulty_for_team(self, team_id: int) -> int:
        """Get the difficulty rating for a specific team"""
        if self.team_h == team_id:
            return self.team_h_difficulty
        elif self.team_a == team_id:
            return self.team_a_difficulty
        return 0
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Fixture':
        """Create a Fixture instance from API data"""
        return cls(
            id=data.get('id', 0),
            code=data.get('code', 0),
            event=data.get('event'),
            finished=data.get('finished', False),
            finished_provisional=data.get('finished_provisional', False),
            kickoff_time=data.get('kickoff_time'),
            minutes=data.get('minutes', 0),
            provisional_start_time=data.get('provisional_start_time', False),
            started=data.get('started', False),
            team_a=data.get('team_a', 0),
            team_a_score=data.get('team_a_score'),
            team_h=data.get('team_h', 0),
            team_h_score=data.get('team_h_score'),
            team_a_difficulty=data.get('team_a_difficulty', 0),
            team_h_difficulty=data.get('team_h_difficulty', 0),
            pulse_id=data.get('pulse_id', 0)
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert Fixture instance to dictionary"""
        return {
            'id': self.id,
            'code': self.code,
            'event': self.event,
            'finished': self.finished,
            'finished_provisional': self.finished_provisional,
            'kickoff_time': self.kickoff_time,
            'minutes': self.minutes,
            'provisional_start_time': self.provisional_start_time,
            'started': self.started,
            'team_a': self.team_a,
            'team_a_score': self.team_a_score,
            'team_h': self.team_h,
            'team_h_score': self.team_h_score,
            'team_a_difficulty': self.team_a_difficulty,
            'team_h_difficulty': self.team_h_difficulty,
            'pulse_id': self.pulse_id
        }
