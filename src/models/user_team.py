"""
User team management models
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime

@dataclass
class Transfer:
    """Represents a planned transfer"""
    
    gameweek: int
    player_out: int  # Player ID to transfer out
    player_in: int   # Player ID to transfer in
    cost: int        # Transfer cost (can be negative for profit)
    reason: str = "" # Optional reason for the transfer
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert Transfer to dictionary"""
        return {
            'gameweek': self.gameweek,
            'player_out': self.player_out,
            'player_in': self.player_in,
            'cost': self.cost,
            'reason': self.reason
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Transfer':
        """Create Transfer from dictionary"""
        return cls(
            gameweek=data.get('gameweek', 0),
            player_out=data.get('player_out', 0),
            player_in=data.get('player_in', 0),
            cost=data.get('cost', 0),
            reason=data.get('reason', '')
        )

@dataclass
class UserTeam:
    """Represents a user's FPL team"""
    
    # Team composition (15 players total)
    goalkeepers: List[int] = field(default_factory=list)  # 2 GKs
    defenders: List[int] = field(default_factory=list)    # 5 DEFs
    midfielders: List[int] = field(default_factory=list)  # 5 MIDs
    forwards: List[int] = field(default_factory=list)     # 3 FWDs
    
    # Captain and vice-captain
    captain: Optional[int] = None
    vice_captain: Optional[int] = None
    
    # Starting XI (11 players)
    starting_xi: List[int] = field(default_factory=list)
    
    # Bench (4 players)
    bench: List[int] = field(default_factory=list)
    
    # Team metadata
    team_name: str = "My FPL Team"
    starting_gameweek: int = 1
    current_budget: float = 100.0  # Starting budget in millions
    
    # Transfer plans
    planned_transfers: List[Transfer] = field(default_factory=list)
    
    # Team history
    created_at: datetime = field(default_factory=datetime.now)
    last_modified: datetime = field(default_factory=datetime.now)
    
    def get_all_players(self) -> List[int]:
        """Get all player IDs in the team"""
        return (self.goalkeepers + self.defenders + 
                self.midfielders + self.forwards)
    
    def get_players_by_position(self, position: str) -> List[int]:
        """Get players by position"""
        position_map = {
            'GK': self.goalkeepers,
            'DEF': self.defenders,
            'MID': self.midfielders,
            'FWD': self.forwards
        }
        return position_map.get(position.upper(), [])
    
    def add_player(self, player_id: int, position: str) -> bool:
        """Add a player to the team"""
        position = position.upper()
        
        if position == 'GK' and len(self.goalkeepers) < 2:
            self.goalkeepers.append(player_id)
            self.last_modified = datetime.now()
            return True
        elif position == 'DEF' and len(self.defenders) < 5:
            self.defenders.append(player_id)
            self.last_modified = datetime.now()
            return True
        elif position == 'MID' and len(self.midfielders) < 5:
            self.midfielders.append(player_id)
            self.last_modified = datetime.now()
            return True
        elif position == 'FWD' and len(self.forwards) < 3:
            self.forwards.append(player_id)
            self.last_modified = datetime.now()
            return True
        
        return False
    
    def remove_player(self, player_id: int) -> bool:
        """Remove a player from the team"""
        removed = False
        
        if player_id in self.goalkeepers:
            self.goalkeepers.remove(player_id)
            removed = True
        elif player_id in self.defenders:
            self.defenders.remove(player_id)
            removed = True
        elif player_id in self.midfielders:
            self.midfielders.remove(player_id)
            removed = True
        elif player_id in self.forwards:
            self.forwards.remove(player_id)
            removed = True
        
        if removed:
            self.last_modified = datetime.now()
            # Remove from starting XI and bench if present
            if player_id in self.starting_xi:
                self.starting_xi.remove(player_id)
            if player_id in self.bench:
                self.bench.remove(player_id)
            # Remove captain/vice-captain if applicable
            if self.captain == player_id:
                self.captain = None
            if self.vice_captain == player_id:
                self.vice_captain = None
        
        return removed
    
    def is_team_complete(self) -> bool:
        """Check if the team has the required number of players"""
        return (len(self.goalkeepers) == 2 and 
                len(self.defenders) == 5 and 
                len(self.midfielders) == 5 and 
                len(self.forwards) == 3)
    
    def add_transfer(self, transfer: Transfer):
        """Add a planned transfer"""
        self.planned_transfers.append(transfer)
        self.planned_transfers.sort(key=lambda x: x.gameweek)
        self.last_modified = datetime.now()
    
    def remove_transfer(self, gameweek: int, player_out: int, player_in: int):
        """Remove a planned transfer"""
        self.planned_transfers = [
            t for t in self.planned_transfers 
            if not (t.gameweek == gameweek and 
                   t.player_out == player_out and 
                   t.player_in == player_in)
        ]
        self.last_modified = datetime.now()
    
    def get_transfers_for_gameweek(self, gameweek: int) -> List[Transfer]:
        """Get all planned transfers for a specific gameweek"""
        return [t for t in self.planned_transfers if t.gameweek == gameweek]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert UserTeam to dictionary"""
        return {
            'goalkeepers': self.goalkeepers,
            'defenders': self.defenders,
            'midfielders': self.midfielders,
            'forwards': self.forwards,
            'captain': self.captain,
            'vice_captain': self.vice_captain,
            'starting_xi': self.starting_xi,
            'bench': self.bench,
            'team_name': self.team_name,
            'starting_gameweek': self.starting_gameweek,
            'current_budget': self.current_budget,
            'planned_transfers': [t.to_dict() for t in self.planned_transfers],
            'created_at': self.created_at.isoformat(),
            'last_modified': self.last_modified.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'UserTeam':
        """Create UserTeam from dictionary"""
        team = cls()
        team.goalkeepers = data.get('goalkeepers', [])
        team.defenders = data.get('defenders', [])
        team.midfielders = data.get('midfielders', [])
        team.forwards = data.get('forwards', [])
        team.captain = data.get('captain')
        team.vice_captain = data.get('vice_captain')
        team.starting_xi = data.get('starting_xi', [])
        team.bench = data.get('bench', [])
        team.team_name = data.get('team_name', 'My FPL Team')
        team.starting_gameweek = data.get('starting_gameweek', 1)
        team.current_budget = data.get('current_budget', 100.0)
        
        # Convert transfer dictionaries back to Transfer objects
        transfers_data = data.get('planned_transfers', [])
        team.planned_transfers = [Transfer.from_dict(t) for t in transfers_data]
        
        # Parse datetime strings
        created_at_str = data.get('created_at')
        if created_at_str:
            team.created_at = datetime.fromisoformat(created_at_str)
        
        last_modified_str = data.get('last_modified')
        if last_modified_str:
            team.last_modified = datetime.fromisoformat(last_modified_str)
        
        return team
