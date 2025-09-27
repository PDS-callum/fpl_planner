"""
Team Manager GUI component
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import List, Dict, Any, Optional
import logging

from ..data.storage import DataStorage
from ..models.user_team import UserTeam

class TeamManagerFrame(ttk.Frame):
    """Frame for managing saved teams"""
    
    def __init__(self, parent, storage: DataStorage, main_window):
        super().__init__(parent)
        self.storage = storage
        self.main_window = main_window
        self.logger = logging.getLogger(__name__)
        
        # Setup UI
        self._create_widgets()
        self._refresh_teams_list()
    
    def _create_widgets(self):
        """Create the team manager widgets"""
        # Main container
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Top controls
        controls_frame = ttk.Frame(main_frame)
        controls_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(controls_frame, text="Refresh", command=self._refresh_teams_list).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(controls_frame, text="Load Team", command=self._load_team).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(controls_frame, text="Delete Team", command=self._delete_team).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(controls_frame, text="Rename Team", command=self._rename_team).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(controls_frame, text="Duplicate Team", command=self._duplicate_team).pack(side=tk.LEFT, padx=(0, 5))
        
        # Teams list
        teams_frame = ttk.LabelFrame(main_frame, text="Saved Teams", padding=10)
        teams_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Treeview for teams
        columns = ("Name", "Created", "Modified", "Players", "Transfers", "Budget")
        self.teams_tree = ttk.Treeview(teams_frame, columns=columns, show="headings", height=15)
        
        # Configure columns
        self.teams_tree.heading("Name", text="Team Name")
        self.teams_tree.heading("Created", text="Created")
        self.teams_tree.heading("Modified", text="Modified")
        self.teams_tree.heading("Players", text="Players")
        self.teams_tree.heading("Transfers", text="Transfers")
        self.teams_tree.heading("Budget", text="Budget")
        
        self.teams_tree.column("Name", width=200)
        self.teams_tree.column("Created", width=120)
        self.teams_tree.column("Modified", width=120)
        self.teams_tree.column("Players", width=80)
        self.teams_tree.column("Transfers", width=80)
        self.teams_tree.column("Budget", width=100)
        
        # Scrollbar for teams
        teams_scrollbar = ttk.Scrollbar(teams_frame, orient=tk.VERTICAL, command=self.teams_tree.yview)
        self.teams_tree.configure(yscrollcommand=teams_scrollbar.set)
        
        self.teams_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        teams_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Team details
        details_frame = ttk.LabelFrame(main_frame, text="Team Details", padding=10)
        details_frame.pack(fill=tk.X)
        
        # Details text
        self.details_text = tk.Text(details_frame, height=8, wrap=tk.WORD)
        details_scrollbar = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=self.details_text.yview)
        self.details_text.configure(yscrollcommand=details_scrollbar.set)
        
        self.details_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        details_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind events
        self.teams_tree.bind("<Button-1>", self._on_team_selected)
        self.teams_tree.bind("<Double-1>", lambda e: self._load_team())
    
    def _refresh_teams_list(self):
        """Refresh the teams list"""
        try:
            # Clear existing items
            for item in self.teams_tree.get_children():
                self.teams_tree.delete(item)
            
            # Get all team names
            team_names = self.storage.get_all_team_names()
            
            # Add teams to tree
            for team_name in team_names:
                team = self.storage.load_user_team(team_name)
                if team:
                    # Format dates
                    created = team.created_at.strftime("%Y-%m-%d %H:%M")
                    modified = team.last_modified.strftime("%Y-%m-%d %H:%M")
                    
                    # Count players
                    player_count = len(team.get_all_players())
                    
                    # Count transfers
                    transfer_count = len(team.planned_transfers)
                    
                    # Budget
                    budget = f"£{team.current_budget:.1f}m"
                    
                    self.teams_tree.insert("", tk.END, values=(
                        team_name,
                        created,
                        modified,
                        player_count,
                        transfer_count,
                        budget
                    ), tags=(team_name,))
        
        except Exception as e:
            self.logger.error(f"Failed to refresh teams list: {e}")
            messagebox.showerror("Error", f"Failed to refresh teams list: {e}")
    
    def _on_team_selected(self, event):
        """Handle team selection"""
        selection = self.teams_tree.selection()
        if not selection:
            return
        
        # Get team name from selection
        item = self.teams_tree.item(selection[0])
        team_name = item['tags'][0]
        
        # Load team details
        team = self.storage.load_user_team(team_name)
        if team:
            self._show_team_details(team)
    
    def _show_team_details(self, team: UserTeam):
        """Show detailed information about a team"""
        details = []
        details.append(f"Team Name: {team.team_name}")
        details.append(f"Starting Gameweek: {team.starting_gameweek}")
        details.append(f"Current Budget: £{team.current_budget:.1f}m")
        details.append(f"Created: {team.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        details.append(f"Last Modified: {team.last_modified.strftime('%Y-%m-%d %H:%M:%S')}")
        details.append("")
        
        # Team composition
        details.append("Team Composition:")
        details.append(f"Goalkeepers: {len(team.goalkeepers)}/2")
        details.append(f"Defenders: {len(team.defenders)}/5")
        details.append(f"Midfielders: {len(team.midfielders)}/5")
        details.append(f"Forwards: {len(team.forwards)}/3")
        details.append("")
        
        # Players
        details.append("Players:")
        for player_id in team.goalkeepers:
            player_name = self.main_window.fpl_manager.get_player_name(player_id)
            details.append(f"  GK: {player_name}")
        
        for player_id in team.defenders:
            player_name = self.main_window.fpl_manager.get_player_name(player_id)
            details.append(f"  DEF: {player_name}")
        
        for player_id in team.midfielders:
            player_name = self.main_window.fpl_manager.get_player_name(player_id)
            details.append(f"  MID: {player_name}")
        
        for player_id in team.forwards:
            player_name = self.main_window.fpl_manager.get_player_name(player_id)
            details.append(f"  FWD: {player_name}")
        
        details.append("")
        
        # Transfers
        if team.planned_transfers:
            details.append("Planned Transfers:")
            for transfer in team.planned_transfers:
                player_out_name = self.main_window.fpl_manager.get_player_name(transfer.player_out)
                player_in_name = self.main_window.fpl_manager.get_player_name(transfer.player_in)
                details.append(f"  GW{transfer.gameweek}: {player_out_name} → {player_in_name}")
                if transfer.reason:
                    details.append(f"    Reason: {transfer.reason}")
        else:
            details.append("No planned transfers")
        
        # Update details text
        self.details_text.delete(1.0, tk.END)
        self.details_text.insert(1.0, "\n".join(details))
    
    def _load_team(self):
        """Load the selected team"""
        selection = self.teams_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a team to load.")
            return
        
        # Get team name from selection
        item = self.teams_tree.item(selection[0])
        team_name = item['tags'][0]
        
        # Load team
        team = self.storage.load_user_team(team_name)
        if team:
            self.main_window.set_current_team(team)
            messagebox.showinfo("Success", f"Loaded team: {team_name}")
            self.logger.info(f"Loaded team: {team_name}")
        else:
            messagebox.showerror("Error", f"Failed to load team: {team_name}")
    
    def _delete_team(self):
        """Delete the selected team"""
        selection = self.teams_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a team to delete.")
            return
        
        # Get team name from selection
        item = self.teams_tree.item(selection[0])
        team_name = item['tags'][0]
        
        # Confirm deletion
        if messagebox.askyesno("Delete Team", f"Are you sure you want to delete the team '{team_name}'?"):
            if self.storage.delete_user_team(team_name):
                self._refresh_teams_list()
                self.details_text.delete(1.0, tk.END)
                messagebox.showinfo("Success", f"Deleted team: {team_name}")
                self.logger.info(f"Deleted team: {team_name}")
            else:
                messagebox.showerror("Error", f"Failed to delete team: {team_name}")
    
    def _rename_team(self):
        """Rename the selected team"""
        selection = self.teams_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a team to rename.")
            return
        
        # Get team name from selection
        item = self.teams_tree.item(selection[0])
        old_name = item['tags'][0]
        
        # Get new name
        new_name = simpledialog.askstring("Rename Team", "Enter new team name:", initialvalue=old_name)
        if new_name and new_name != old_name:
            if self.storage.update_team_name(old_name, new_name):
                self._refresh_teams_list()
                messagebox.showinfo("Success", f"Renamed team: {old_name} → {new_name}")
                self.logger.info(f"Renamed team: {old_name} → {new_name}")
            else:
                messagebox.showerror("Error", f"Failed to rename team: {old_name}")
    
    def _duplicate_team(self):
        """Duplicate the selected team"""
        selection = self.teams_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a team to duplicate.")
            return
        
        # Get team name from selection
        item = self.teams_tree.item(selection[0])
        original_name = item['tags'][0]
        
        # Get new name
        new_name = simpledialog.askstring("Duplicate Team", "Enter name for duplicated team:", 
                                        initialvalue=f"{original_name} (Copy)")
        if new_name:
            # Load original team
            original_team = self.storage.load_user_team(original_name)
            if original_team:
                # Create duplicate
                duplicate_team = UserTeam()
                duplicate_team.team_name = new_name
                duplicate_team.goalkeepers = original_team.goalkeepers.copy()
                duplicate_team.defenders = original_team.defenders.copy()
                duplicate_team.midfielders = original_team.midfielders.copy()
                duplicate_team.forwards = original_team.forwards.copy()
                duplicate_team.captain = original_team.captain
                duplicate_team.vice_captain = original_team.vice_captain
                duplicate_team.starting_xi = original_team.starting_xi.copy()
                duplicate_team.bench = original_team.bench.copy()
                duplicate_team.starting_gameweek = original_team.starting_gameweek
                duplicate_team.current_budget = original_team.current_budget
                duplicate_team.planned_transfers = original_team.planned_transfers.copy()
                
                # Save duplicate
                saved_name = self.storage.save_user_team(duplicate_team, new_name)
                self._refresh_teams_list()
                messagebox.showinfo("Success", f"Duplicated team: {original_name} → {saved_name}")
                self.logger.info(f"Duplicated team: {original_name} → {saved_name}")
            else:
                messagebox.showerror("Error", f"Failed to load original team: {original_name}")
    
    def on_team_changed(self, team: Optional[UserTeam]):
        """Handle team change event (not used in team manager)"""
        pass
    
    def refresh_data(self):
        """Refresh all data"""
        self._refresh_teams_list()
