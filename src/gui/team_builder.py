"""
Team Builder GUI component
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict, Any, Optional
import logging

from ..models.user_team import UserTeam
from ..models.player import Player
from .styles import ModernWidgets

class TeamBuilderFrame(ttk.Frame):
    """Frame for building and managing FPL teams"""
    
    def __init__(self, parent, fpl_manager, main_window):
        super().__init__(parent)
        self.fpl_manager = fpl_manager
        self.main_window = main_window
        self.logger = logging.getLogger(__name__)
        
        # Current team
        self.current_team: Optional[UserTeam] = None
        
        # Player data cache
        self.players_cache: Dict[str, List[Dict]] = {}
        
        # Setup UI
        self._create_widgets()
        self._load_player_data()
    
    def _create_widgets(self):
        """Create the team builder widgets"""
        # Main container with padding
        main_frame = ttk.Frame(self, style='Surface.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Left panel - Player selection
        left_card = ModernWidgets.create_card_frame(main_frame)
        left_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Header for left panel
        left_header = ttk.Frame(left_card, style='Surface.TFrame')
        left_header.pack(fill=tk.X, padx=15, pady=(15, 10))
        
        left_title = ModernWidgets.create_heading_label(left_header, "🔍 Player Selection")
        left_title.pack(anchor=tk.W)
        
        left_content = ttk.Frame(left_card, style='Surface.TFrame')
        left_content.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Position filter
        filter_frame = ttk.Frame(left_content, style='Surface.TFrame')
        filter_frame.pack(fill=tk.X, pady=(0, 15))
        
        ModernWidgets.create_body_label(filter_frame, "Position:").pack(side=tk.LEFT)
        self.position_var = tk.StringVar(value="ALL")
        position_combo = ModernWidgets.create_modern_combobox(filter_frame, 
                                                             textvariable=self.position_var, 
                                                             values=["ALL", "GK", "DEF", "MID", "FWD"], 
                                                             state="readonly", width=12)
        position_combo.pack(side=tk.LEFT, padx=(8, 0))
        position_combo.bind("<<ComboboxSelected>>", self._on_position_filter_changed)
        
        # Team filter
        ModernWidgets.create_body_label(filter_frame, "Team:").pack(side=tk.LEFT, padx=(25, 0))
        self.team_var = tk.StringVar(value="ALL")
        self.team_combo = ModernWidgets.create_modern_combobox(filter_frame, 
                                                              textvariable=self.team_var, 
                                                              state="readonly", width=18)
        self.team_combo.pack(side=tk.LEFT, padx=(8, 0))
        self.team_combo.bind("<<ComboboxSelected>>", self._on_team_filter_changed)
        
        # Player list
        list_frame = ttk.Frame(left_content, style='Surface.TFrame')
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Treeview for players
        columns = ("Name", "Team", "Position", "Cost", "Points", "Form")
        self.player_tree = ModernWidgets.create_modern_treeview(list_frame, columns=columns, show="headings", height=12)
        
        # Configure columns
        self.player_tree.heading("Name", text="Name")
        self.player_tree.heading("Team", text="Team")
        self.player_tree.heading("Position", text="Pos")
        self.player_tree.heading("Cost", text="Cost")
        self.player_tree.heading("Points", text="Points")
        self.player_tree.heading("Form", text="Form")
        
        self.player_tree.column("Name", width=150)
        self.player_tree.column("Team", width=100)
        self.player_tree.column("Position", width=50)
        self.player_tree.column("Cost", width=60)
        self.player_tree.column("Points", width=60)
        self.player_tree.column("Form", width=60)
        
        # Scrollbar for player list
        player_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.player_tree.yview)
        self.player_tree.configure(yscrollcommand=player_scrollbar.set)
        
        self.player_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        player_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Add player button
        add_button = ModernWidgets.create_primary_button(left_content, text="➕ Add to Team", command=self._add_player_to_team)
        add_button.pack(pady=(0, 0))
        
        # Right panel - Current team
        right_card = ModernWidgets.create_card_frame(main_frame)
        right_card.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        # Header for right panel
        right_header = ttk.Frame(right_card, style='Surface.TFrame')
        right_header.pack(fill=tk.X, padx=15, pady=(15, 10))
        
        right_title = ModernWidgets.create_heading_label(right_header, "⚽ Current Team")
        right_title.pack(anchor=tk.W)
        
        right_content = ttk.Frame(right_card, style='Surface.TFrame')
        right_content.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Team info
        info_frame = ttk.Frame(right_content, style='Surface.TFrame')
        info_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.team_name_label = ModernWidgets.create_subheading_label(info_frame, "Team Name: My FPL Team")
        self.team_name_label.pack(anchor=tk.W)
        
        self.budget_label = ModernWidgets.create_primary_label(info_frame, "Budget: £100.0m")
        self.budget_label.pack(anchor=tk.W, pady=(2, 0))
        
        # Team composition
        composition_frame = ttk.Frame(right_content, style='Surface.TFrame')
        composition_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Goalkeepers
        gk_frame = ModernWidgets.create_card_frame(composition_frame)
        gk_frame.pack(fill=tk.X, pady=(0, 8))
        
        gk_header = ttk.Frame(gk_frame, style='Surface.TFrame')
        gk_header.pack(fill=tk.X, padx=10, pady=(8, 5))
        
        ModernWidgets.create_subheading_label(gk_header, "🥅 Goalkeepers (2)").pack(anchor=tk.W)
        
        self.gk_listbox = tk.Listbox(gk_frame, height=3, font=("Segoe UI", 9))
        self.gk_listbox.pack(fill=tk.X, padx=10, pady=(0, 8))
        
        # Defenders
        def_frame = ModernWidgets.create_card_frame(composition_frame)
        def_frame.pack(fill=tk.X, pady=(0, 8))
        
        def_header = ttk.Frame(def_frame, style='Surface.TFrame')
        def_header.pack(fill=tk.X, padx=10, pady=(8, 5))
        
        ModernWidgets.create_subheading_label(def_header, "🛡️ Defenders (5)").pack(anchor=tk.W)
        
        self.def_listbox = tk.Listbox(def_frame, height=3, font=("Segoe UI", 9))
        self.def_listbox.pack(fill=tk.X, padx=10, pady=(0, 8))
        
        # Midfielders
        mid_frame = ModernWidgets.create_card_frame(composition_frame)
        mid_frame.pack(fill=tk.X, pady=(0, 8))
        
        mid_header = ttk.Frame(mid_frame, style='Surface.TFrame')
        mid_header.pack(fill=tk.X, padx=10, pady=(8, 5))
        
        ModernWidgets.create_subheading_label(mid_header, "⚽ Midfielders (5)").pack(anchor=tk.W)
        
        self.mid_listbox = tk.Listbox(mid_frame, height=3, font=("Segoe UI", 9))
        self.mid_listbox.pack(fill=tk.X, padx=10, pady=(0, 8))
        
        # Forwards
        fwd_frame = ModernWidgets.create_card_frame(composition_frame)
        fwd_frame.pack(fill=tk.X, pady=(0, 8))
        
        fwd_header = ttk.Frame(fwd_frame, style='Surface.TFrame')
        fwd_header.pack(fill=tk.X, padx=10, pady=(8, 5))
        
        ModernWidgets.create_subheading_label(fwd_header, "🎯 Forwards (3)").pack(anchor=tk.W)
        
        self.fwd_listbox = tk.Listbox(fwd_frame, height=3, font=("Segoe UI", 9))
        self.fwd_listbox.pack(fill=tk.X, padx=10, pady=(0, 8))
        
        # Remove player button
        remove_button = ModernWidgets.create_secondary_button(right_content, text="🗑️ Remove Selected", command=self._remove_player_from_team)
        remove_button.pack(pady=(0, 0))
        
        # Bind events
        self.player_tree.bind("<Double-1>", lambda e: self._add_player_to_team())
        self.gk_listbox.bind("<Double-1>", lambda e: self._remove_player_from_team())
        self.def_listbox.bind("<Double-1>", lambda e: self._remove_player_from_team())
        self.mid_listbox.bind("<Double-1>", lambda e: self._remove_player_from_team())
        self.fwd_listbox.bind("<Double-1>", lambda e: self._remove_player_from_team())
    
    def _load_player_data(self):
        """Load player data from FPL API"""
        try:
            # Load teams for filter
            teams = self.fpl_manager.get_teams()
            team_names = ["ALL"] + [team.get('name', '') for team in teams]
            self.team_combo['values'] = team_names
            
            # Load players
            self._refresh_player_list()
            
        except Exception as e:
            self.logger.error(f"Failed to load player data: {e}")
            messagebox.showerror("Error", f"Failed to load player data: {e}")
    
    def _refresh_player_list(self):
        """Refresh the player list based on current filters"""
        try:
            # Clear existing items
            for item in self.player_tree.get_children():
                self.player_tree.delete(item)
            
            # Get filter values
            position_filter = self.position_var.get()
            team_filter = self.team_var.get()
            
            # Get players based on position filter
            if position_filter == "ALL":
                positions = ["GK", "DEF", "MID", "FWD"]
                all_players = []
                for pos in positions:
                    players = self.fpl_manager.get_players_by_position(pos)
                    all_players.extend(players)
            else:
                all_players = self.fpl_manager.get_players_by_position(position_filter)
            
            # Filter by team if specified
            if team_filter != "ALL":
                teams = self.fpl_manager.get_teams()
                team_id = None
                for team in teams:
                    if team.get('name') == team_filter:
                        team_id = team.get('id')
                        break
                
                if team_id:
                    all_players = [p for p in all_players if p.get('team') == team_id]
            
            # Add players to tree
            for player in all_players:
                player_id = player.get('id')
                name = f"{player.get('first_name', '')} {player.get('second_name', '')}".strip()
                team_name = self.fpl_manager.get_team_name(player.get('team', 0))
                
                # Position mapping
                position_map = {1: 'GK', 2: 'DEF', 3: 'MID', 4: 'FWD'}
                position = position_map.get(player.get('element_type'), 'UNKNOWN')
                
                cost = f"£{player.get('now_cost', 0) / 10:.1f}m"
                points = player.get('total_points', 0)
                form = player.get('form', 0.0)
                
                self.player_tree.insert("", tk.END, values=(
                    name, team_name, position, cost, points, form
                ), tags=(str(player_id),))
            
            # Sort by points (descending)
            self.player_tree.heading("Points", command=lambda: self._sort_by_column("Points", True))
            
        except Exception as e:
            self.logger.error(f"Failed to refresh player list: {e}")
            messagebox.showerror("Error", f"Failed to refresh player list: {e}")
    
    def _sort_by_column(self, column, reverse=False):
        """Sort treeview by column"""
        # Get all items
        items = [(self.player_tree.set(item, column), item) for item in self.player_tree.get_children("")]
        
        # Sort items
        try:
            # Try to sort as numbers first
            items.sort(key=lambda x: float(x[0]) if x[0].replace('.', '').replace('m', '').replace('£', '').isdigit() else x[0], reverse=reverse)
        except:
            # Fall back to string sorting
            items.sort(key=lambda x: x[0], reverse=reverse)
        
        # Rearrange items
        for index, (val, item) in enumerate(items):
            self.player_tree.move(item, "", index)
    
    def _on_position_filter_changed(self, event=None):
        """Handle position filter change"""
        self._refresh_player_list()
    
    def _on_team_filter_changed(self, event=None):
        """Handle team filter change"""
        self._refresh_player_list()
    
    def _add_player_to_team(self):
        """Add selected player to team"""
        if not self.current_team:
            messagebox.showwarning("No Team", "No team loaded. Please create or load a team first.")
            return
        
        selection = self.player_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a player to add.")
            return
        
        # Get player ID from selection
        item = self.player_tree.item(selection[0])
        player_id = int(item['tags'][0])
        
        # Get player data
        bootstrap = self.fpl_manager.get_bootstrap_data()
        if not bootstrap or 'elements' not in bootstrap:
            messagebox.showerror("Error", "Could not fetch player data.")
            return
        
        player_data = None
        for p in bootstrap['elements']:
            if p.get('id') == player_id:
                player_data = p
                break
        
        if not player_data:
            messagebox.showerror("Error", "Player data not found.")
            return
        
        # Get position
        position_map = {1: 'GK', 2: 'DEF', 3: 'MID', 4: 'FWD'}
        position = position_map.get(player_data.get('element_type'), 'UNKNOWN')
        
        # Check if player is already in team
        if player_id in self.current_team.get_all_players():
            messagebox.showwarning("Player Exists", "This player is already in your team.")
            return
        
        # Add player to team
        if self.current_team.add_player(player_id, position):
            self._update_team_display()
            self.logger.info(f"Added player {player_id} to team")
        else:
            messagebox.showwarning("Team Full", f"Cannot add more {position} players. Team is full for this position.")
    
    def _remove_player_from_team(self):
        """Remove selected player from team"""
        if not self.current_team:
            return
        
        # Find which listbox has selection
        selected_listbox = None
        selected_index = None
        
        for listbox in [self.gk_listbox, self.def_listbox, self.mid_listbox, self.fwd_listbox]:
            selection = listbox.curselection()
            if selection:
                selected_listbox = listbox
                selected_index = selection[0]
                break
        
        if not selected_listbox or selected_index is None:
            messagebox.showwarning("No Selection", "Please select a player to remove.")
            return
        
        # Get player ID from listbox
        player_text = selected_listbox.get(selected_index)
        # Extract player ID from text (assuming format "Name (ID)")
        try:
            player_id = int(player_text.split('(')[-1].split(')')[0])
        except:
            messagebox.showerror("Error", "Could not identify player to remove.")
            return
        
        # Remove player from team
        if self.current_team.remove_player(player_id):
            self._update_team_display()
            self.logger.info(f"Removed player {player_id} from team")
        else:
            messagebox.showerror("Error", "Failed to remove player from team.")
    
    def _update_team_display(self):
        """Update the team display"""
        if not self.current_team:
            return
        
        # Update team info
        self.team_name_label.config(text=f"Team Name: {self.current_team.team_name}")
        self.budget_label.config(text=f"Budget: £{self.current_team.current_budget:.1f}m")
        
        # Clear all listboxes
        for listbox in [self.gk_listbox, self.def_listbox, self.mid_listbox, self.fwd_listbox]:
            listbox.delete(0, tk.END)
        
        # Populate listboxes
        self._populate_position_listbox(self.gk_listbox, self.current_team.goalkeepers)
        self._populate_position_listbox(self.def_listbox, self.current_team.defenders)
        self._populate_position_listbox(self.mid_listbox, self.current_team.midfielders)
        self._populate_position_listbox(self.fwd_listbox, self.current_team.forwards)
    
    def _populate_position_listbox(self, listbox, player_ids):
        """Populate a position listbox with player names"""
        for player_id in player_ids:
            player_name = self.fpl_manager.get_player_name(player_id)
            listbox.insert(tk.END, f"{player_name} ({player_id})")
    
    def on_team_changed(self, team: Optional[UserTeam]):
        """Handle team change event"""
        self.current_team = team
        self._update_team_display()
    
    def refresh_data(self):
        """Refresh all data"""
        self._load_player_data()
        if self.current_team:
            self._update_team_display()
