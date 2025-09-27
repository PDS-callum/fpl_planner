"""
Data persistence module for storing user teams and settings
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime

from ..models.user_team import UserTeam

class DataStorage:
    """Handles data persistence for user teams and settings"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.teams_file = self.data_dir / "user_teams.json"
        self.settings_file = self.data_dir / "settings.json"
        
        self.logger = logging.getLogger(__name__)
        
        # Initialize files if they don't exist
        self._initialize_files()
    
    def _initialize_files(self):
        """Initialize data files if they don't exist"""
        if not self.teams_file.exists():
            self._save_json(self.teams_file, {})
        
        if not self.settings_file.exists():
            default_settings = {
                "last_updated": datetime.now().isoformat(),
                "auto_save": True,
                "theme": "default",
                "window_size": {"width": 1200, "height": 800}
            }
            self._save_json(self.settings_file, default_settings)
    
    def _save_json(self, file_path: Path, data: Any):
        """Save data to JSON file"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Failed to save {file_path}: {e}")
            raise
    
    def _load_json(self, file_path: Path) -> Any:
        """Load data from JSON file"""
        try:
            if not file_path.exists():
                return {}
            
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to load {file_path}: {e}")
            return {}
    
    def save_user_team(self, team: UserTeam, team_name: Optional[str] = None):
        """Save a user team"""
        teams_data = self._load_json(self.teams_file)
        
        # Use provided name or team's own name
        save_name = team_name or team.team_name
        
        # Ensure unique name
        original_name = save_name
        counter = 1
        while save_name in teams_data:
            save_name = f"{original_name} ({counter})"
            counter += 1
        
        teams_data[save_name] = team.to_dict()
        self._save_json(self.teams_file, teams_data)
        
        self.logger.info(f"Saved team: {save_name}")
        return save_name
    
    def load_user_team(self, team_name: str) -> Optional[UserTeam]:
        """Load a user team by name"""
        teams_data = self._load_json(self.teams_file)
        
        if team_name not in teams_data:
            self.logger.warning(f"Team not found: {team_name}")
            return None
        
        try:
            team_data = teams_data[team_name]
            team = UserTeam.from_dict(team_data)
            self.logger.info(f"Loaded team: {team_name}")
            return team
        except Exception as e:
            self.logger.error(f"Failed to load team {team_name}: {e}")
            return None
    
    def get_all_team_names(self) -> List[str]:
        """Get all saved team names"""
        teams_data = self._load_json(self.teams_file)
        return list(teams_data.keys())
    
    def delete_user_team(self, team_name: str) -> bool:
        """Delete a user team"""
        teams_data = self._load_json(self.teams_file)
        
        if team_name not in teams_data:
            self.logger.warning(f"Team not found for deletion: {team_name}")
            return False
        
        del teams_data[team_name]
        self._save_json(self.teams_file, teams_data)
        
        self.logger.info(f"Deleted team: {team_name}")
        return True
    
    def update_team_name(self, old_name: str, new_name: str) -> bool:
        """Update a team's name"""
        teams_data = self._load_json(self.teams_file)
        
        if old_name not in teams_data:
            self.logger.warning(f"Team not found for rename: {old_name}")
            return False
        
        if new_name in teams_data:
            self.logger.warning(f"Team name already exists: {new_name}")
            return False
        
        # Move team data to new name
        teams_data[new_name] = teams_data[old_name]
        del teams_data[old_name]
        
        # Update the team's internal name
        teams_data[new_name]['team_name'] = new_name
        
        self._save_json(self.teams_file, teams_data)
        
        self.logger.info(f"Renamed team: {old_name} -> {new_name}")
        return True
    
    def save_settings(self, settings: Dict[str, Any]):
        """Save application settings"""
        current_settings = self._load_json(self.settings_file)
        current_settings.update(settings)
        current_settings['last_updated'] = datetime.now().isoformat()
        
        self._save_json(self.settings_file, current_settings)
        self.logger.info("Settings saved")
    
    def load_settings(self) -> Dict[str, Any]:
        """Load application settings"""
        return self._load_json(self.settings_file)
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a specific setting value"""
        settings = self.load_settings()
        return settings.get(key, default)
    
    def backup_data(self, backup_dir: str = "backups"):
        """Create a backup of all data"""
        backup_path = Path(backup_dir)
        backup_path.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Backup teams
        teams_backup = backup_path / f"teams_backup_{timestamp}.json"
        if self.teams_file.exists():
            teams_data = self._load_json(self.teams_file)
            self._save_json(teams_backup, teams_data)
        
        # Backup settings
        settings_backup = backup_path / f"settings_backup_{timestamp}.json"
        if self.settings_file.exists():
            settings_data = self._load_json(self.settings_file)
            self._save_json(settings_backup, settings_data)
        
        self.logger.info(f"Backup created: {timestamp}")
        return timestamp
    
    def restore_from_backup(self, backup_timestamp: str, backup_dir: str = "backups"):
        """Restore data from a backup"""
        backup_path = Path(backup_dir)
        
        teams_backup = backup_path / f"teams_backup_{backup_timestamp}.json"
        settings_backup = backup_path / f"settings_backup_{backup_timestamp}.json"
        
        restored = False
        
        if teams_backup.exists():
            teams_data = self._load_json(teams_backup)
            self._save_json(self.teams_file, teams_data)
            restored = True
        
        if settings_backup.exists():
            settings_data = self._load_json(settings_backup)
            self._save_json(self.settings_file, settings_data)
            restored = True
        
        if restored:
            self.logger.info(f"Restored from backup: {backup_timestamp}")
        else:
            self.logger.warning(f"Backup not found: {backup_timestamp}")
        
        return restored
