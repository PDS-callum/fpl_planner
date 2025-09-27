"""
Transfer Planner GUI component
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import List, Dict, Any, Optional
import logging

from ..models.user_team import UserTeam, Transfer

class TransferPlannerFrame(ttk.Frame):
    """Frame for planning transfers"""
    
    def __init__(self, parent, fpl_manager, main_window):
        super().__init__(parent)
        self.fpl_manager = fpl_manager
        self.main_window = main_window
        self.logger = logging.getLogger(__name__)
        
        # Current team
        self.current_team: Optional[UserTeam] = None
        
        # Setup UI
        self._create_widgets()
    
    def _create_widgets(self):
        """Create the transfer planner widgets"""
        # Main container
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Current team and transfers
        left_frame = ttk.LabelFrame(main_frame, text="Transfer Planning", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Gameweek selector
        gw_frame = ttk.Frame(left_frame)
        gw_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(gw_frame, text="Plan transfers for Gameweek:").pack(side=tk.LEFT)
        self.gw_var = tk.StringVar(value="1")
        self.gw_spinbox = ttk.Spinbox(gw_frame, from_=1, to=38, textvariable=self.gw_var, width=10)
        self.gw_spinbox.pack(side=tk.LEFT, padx=(5, 0))
        
        # Current team display
        team_frame = ttk.LabelFrame(left_frame, text="Current Team", padding=5)
        team_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Team listbox
        self.team_listbox = tk.Listbox(team_frame, height=8)
        self.team_listbox.pack(fill=tk.BOTH, expand=True)
        
        # Transfer controls
        transfer_frame = ttk.Frame(left_frame)
        transfer_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(transfer_frame, text="Add Transfer", command=self._add_transfer).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(transfer_frame, text="Remove Transfer", command=self._remove_transfer).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(transfer_frame, text="Clear All", command=self._clear_transfers).pack(side=tk.LEFT)
        
        # Planned transfers
        transfers_frame = ttk.LabelFrame(left_frame, text="Planned Transfers", padding=5)
        transfers_frame.pack(fill=tk.BOTH, expand=True)
        
        # Transfers treeview
        columns = ("GW", "Player Out", "Player In", "Cost", "Reason")
        self.transfers_tree = ttk.Treeview(transfers_frame, columns=columns, show="headings", height=8)
        
        # Configure columns
        self.transfers_tree.heading("GW", text="GW")
        self.transfers_tree.heading("Player Out", text="Player Out")
        self.transfers_tree.heading("Player In", text="Player In")
        self.transfers_tree.heading("Cost", text="Cost")
        self.transfers_tree.heading("Reason", text="Reason")
        
        self.transfers_tree.column("GW", width=40)
        self.transfers_tree.column("Player Out", width=150)
        self.transfers_tree.column("Player In", width=150)
        self.transfers_tree.column("Cost", width=80)
        self.transfers_tree.column("Reason", width=200)
        
        # Scrollbar for transfers
        transfers_scrollbar = ttk.Scrollbar(transfers_frame, orient=tk.VERTICAL, command=self.transfers_tree.yview)
        self.transfers_tree.configure(yscrollcommand=transfers_scrollbar.set)
        
        self.transfers_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        transfers_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Right panel - Player search and analysis
        right_frame = ttk.LabelFrame(main_frame, text="Player Search & Analysis", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Search controls
        search_frame = ttk.Frame(right_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=20)
        self.search_entry.pack(side=tk.LEFT, padx=(5, 0))
        self.search_entry.bind("<KeyRelease>", self._on_search_changed)
        
        ttk.Button(search_frame, text="Search", command=self._search_players).pack(side=tk.LEFT, padx=(5, 0))
        
        # Position filter
        ttk.Label(search_frame, text="Position:").pack(side=tk.LEFT, padx=(20, 0))
        self.search_position_var = tk.StringVar(value="ALL")
        search_position_combo = ttk.Combobox(search_frame, textvariable=self.search_position_var,
                                           values=["ALL", "GK", "DEF", "MID", "FWD"],
                                           state="readonly", width=8)
        search_position_combo.pack(side=tk.LEFT, padx=(5, 0))
        search_position_combo.bind("<<ComboboxSelected>>", self._on_search_position_changed)
        
        # Search results
        results_frame = ttk.LabelFrame(right_frame, text="Search Results", padding=5)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Results treeview
        result_columns = ("Name", "Team", "Position", "Cost", "Points", "Form")
        self.results_tree = ttk.Treeview(results_frame, columns=result_columns, show="headings", height=10)
        
        # Configure result columns
        self.results_tree.heading("Name", text="Name")
        self.results_tree.heading("Team", text="Team")
        self.results_tree.heading("Position", text="Pos")
        self.results_tree.heading("Cost", text="Cost")
        self.results_tree.heading("Points", text="Points")
        self.results_tree.heading("Form", text="Form")
        
        self.results_tree.column("Name", width=120)
        self.results_tree.column("Team", width=100)
        self.results_tree.column("Position", width=50)
        self.results_tree.column("Cost", width=60)
        self.results_tree.column("Points", width=60)
        self.results_tree.column("Form", width=60)
        
        # Scrollbar for results
        results_scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=results_scrollbar.set)
        
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        results_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Player analysis
        analysis_frame = ttk.LabelFrame(right_frame, text="Player Analysis", padding=5)
        analysis_frame.pack(fill=tk.X)
        
        self.analysis_text = tk.Text(analysis_frame, height=6, wrap=tk.WORD)
        analysis_scrollbar = ttk.Scrollbar(analysis_frame, orient=tk.VERTICAL, command=self.analysis_text.yview)
        self.analysis_text.configure(yscrollcommand=analysis_scrollbar.set)
        
        self.analysis_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        analysis_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind events
        self.transfers_tree.bind("<Double-1>", lambda e: self._edit_transfer())
        self.results_tree.bind("<Double-1>", lambda e: self._select_player_for_transfer())
        self.results_tree.bind("<Button-1>", lambda e: self._on_player_selected())
    
    def _add_transfer(self):
        """Add a new transfer"""
        if not self.current_team:
            messagebox.showwarning("No Team", "No team loaded. Please create or load a team first.")
            return
        
        # Get current gameweek
        try:
            gameweek = int(self.gw_var.get())
        except ValueError:
            messagebox.showerror("Invalid Gameweek", "Please enter a valid gameweek number.")
            return
        
        # Show transfer dialog
        dialog = TransferDialog(self, self.current_team, gameweek, self.fpl_manager)
        if dialog.result:
            transfer = dialog.result
            self.current_team.add_transfer(transfer)
            self._update_transfers_display()
            self.logger.info(f"Added transfer for GW{gameweek}")
    
    def _remove_transfer(self):
        """Remove selected transfer"""
        if not self.current_team:
            return
        
        selection = self.transfers_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a transfer to remove.")
            return
        
        # Get transfer details from selection
        item = self.transfers_tree.item(selection[0])
        values = item['values']
        
        gameweek = int(values[0])
        player_out_name = values[1]
        player_in_name = values[2]
        
        # Find and remove the transfer
        transfers = self.current_team.get_transfers_for_gameweek(gameweek)
        for transfer in transfers:
            player_out_name_check = self.fpl_manager.get_player_name(transfer.player_out)
            player_in_name_check = self.fpl_manager.get_player_name(transfer.player_in)
            
            if player_out_name_check == player_out_name and player_in_name_check == player_in_name:
                self.current_team.remove_transfer(gameweek, transfer.player_out, transfer.player_in)
                self._update_transfers_display()
                self.logger.info(f"Removed transfer for GW{gameweek}")
                break
    
    def _edit_transfer(self):
        """Edit selected transfer"""
        # TODO: Implement transfer editing
        messagebox.showinfo("Edit Transfer", "Transfer editing not yet implemented.")
    
    def _clear_transfers(self):
        """Clear all transfers"""
        if not self.current_team:
            return
        
        if messagebox.askyesno("Clear Transfers", "Are you sure you want to clear all planned transfers?"):
            self.current_team.planned_transfers.clear()
            self._update_transfers_display()
            self.logger.info("Cleared all transfers")
    
    def _search_players(self):
        """Search for players"""
        search_term = self.search_var.get().strip().lower()
        position_filter = self.search_position_var.get()
        
        if not search_term:
            return
        
        # Clear existing results
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        try:
            # Get players based on position filter
            if position_filter == "ALL":
                positions = ["GK", "DEF", "MID", "FWD"]
                all_players = []
                for pos in positions:
                    players = self.fpl_manager.get_players_by_position(pos)
                    all_players.extend(players)
            else:
                all_players = self.fpl_manager.get_players_by_position(position_filter)
            
            # Filter by search term
            matching_players = []
            for player in all_players:
                name = f"{player.get('first_name', '')} {player.get('second_name', '')}".strip().lower()
                if search_term in name:
                    matching_players.append(player)
            
            # Add matching players to results
            for player in matching_players[:50]:  # Limit to 50 results
                player_id = player.get('id')
                name = f"{player.get('first_name', '')} {player.get('second_name', '')}".strip()
                team_name = self.fpl_manager.get_team_name(player.get('team', 0))
                
                # Position mapping
                position_map = {1: 'GK', 2: 'DEF', 3: 'MID', 4: 'FWD'}
                position = position_map.get(player.get('element_type'), 'UNKNOWN')
                
                cost = f"£{player.get('now_cost', 0) / 10:.1f}m"
                points = player.get('total_points', 0)
                form = player.get('form', 0.0)
                
                self.results_tree.insert("", tk.END, values=(
                    name, team_name, position, cost, points, form
                ), tags=(str(player_id),))
        
        except Exception as e:
            self.logger.error(f"Failed to search players: {e}")
            messagebox.showerror("Error", f"Failed to search players: {e}")
    
    def _on_search_changed(self, event=None):
        """Handle search text change"""
        # Auto-search after a short delay
        self.after(500, self._search_players)
    
    def _on_search_position_changed(self, event=None):
        """Handle search position filter change"""
        self._search_players()
    
    def _on_player_selected(self):
        """Handle player selection for analysis"""
        selection = self.results_tree.selection()
        if not selection:
            return
        
        # Get player ID from selection
        item = self.results_tree.item(selection[0])
        player_id = int(item['tags'][0])
        
        # Show player analysis
        self._show_player_analysis(player_id)
    
    def _select_player_for_transfer(self):
        """Select player for transfer (placeholder)"""
        # TODO: Implement player selection for transfer
        messagebox.showinfo("Select Player", "Player selection for transfer not yet implemented.")
    
    def _show_player_analysis(self, player_id: int):
        """Show analysis for a specific player"""
        try:
            # Get player data
            bootstrap = self.fpl_manager.get_bootstrap_data()
            if not bootstrap or 'elements' not in bootstrap:
                return
            
            player_data = None
            for p in bootstrap['elements']:
                if p.get('id') == player_id:
                    player_data = p
                    break
            
            if not player_data:
                return
            
            # Generate analysis text
            analysis = []
            analysis.append(f"Player: {player_data.get('first_name', '')} {player_data.get('second_name', '')}")
            analysis.append(f"Team: {self.fpl_manager.get_team_name(player_data.get('team', 0))}")
            analysis.append(f"Position: {['GK', 'DEF', 'MID', 'FWD'][player_data.get('element_type', 1) - 1]}")
            analysis.append(f"Cost: £{player_data.get('now_cost', 0) / 10:.1f}m")
            analysis.append(f"Total Points: {player_data.get('total_points', 0)}")
            analysis.append(f"Points per Game: {player_data.get('points_per_game', 0.0)}")
            analysis.append(f"Form: {player_data.get('form', 0.0)}")
            analysis.append(f"Selected by: {player_data.get('selected_by_percent', 0.0)}%")
            analysis.append("")
            analysis.append("Recent Performance:")
            analysis.append(f"Goals: {player_data.get('goals_scored', 0)}")
            analysis.append(f"Assists: {player_data.get('assists', 0)}")
            analysis.append(f"Clean Sheets: {player_data.get('clean_sheets', 0)}")
            analysis.append(f"Bonus Points: {player_data.get('bonus', 0)}")
            
            # Update analysis text
            self.analysis_text.delete(1.0, tk.END)
            self.analysis_text.insert(1.0, "\n".join(analysis))
        
        except Exception as e:
            self.logger.error(f"Failed to show player analysis: {e}")
    
    def _update_team_display(self):
        """Update the current team display"""
        if not self.current_team:
            self.team_listbox.delete(0, tk.END)
            return
        
        # Clear listbox
        self.team_listbox.delete(0, tk.END)
        
        # Add players to listbox
        for player_id in self.current_team.get_all_players():
            player_name = self.fpl_manager.get_player_name(player_id)
            self.team_listbox.insert(tk.END, f"{player_name} ({player_id})")
    
    def _update_transfers_display(self):
        """Update the transfers display"""
        if not self.current_team:
            return
        
        # Clear existing items
        for item in self.transfers_tree.get_children():
            self.transfers_tree.delete(item)
        
        # Add transfers to tree
        for transfer in self.current_team.planned_transfers:
            player_out_name = self.fpl_manager.get_player_name(transfer.player_out)
            player_in_name = self.fpl_manager.get_player_name(transfer.player_in)
            cost = f"£{transfer.cost / 10:.1f}m" if transfer.cost > 0 else f"-£{abs(transfer.cost) / 10:.1f}m"
            
            self.transfers_tree.insert("", tk.END, values=(
                transfer.gameweek,
                player_out_name,
                player_in_name,
                cost,
                transfer.reason
            ))
    
    def on_team_changed(self, team: Optional[UserTeam]):
        """Handle team change event"""
        self.current_team = team
        self._update_team_display()
        self._update_transfers_display()
    
    def refresh_data(self):
        """Refresh all data"""
        if self.current_team:
            self._update_team_display()
            self._update_transfers_display()

class TransferDialog:
    """Dialog for adding/editing transfers"""
    
    def __init__(self, parent, team: UserTeam, gameweek: int, fpl_manager):
        self.result = None
        self.team = team
        self.gameweek = gameweek
        self.fpl_manager = fpl_manager
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Add Transfer - Gameweek {gameweek}")
        self.dialog.geometry("500x400")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (400 // 2)
        self.dialog.geometry(f"500x400+{x}+{y}")
        
        # Create widgets
        self._create_widgets()
    
    def _create_widgets(self):
        """Create dialog widgets"""
        # Player out selection
        out_frame = ttk.LabelFrame(self.dialog, text="Transfer Out", padding=10)
        out_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(out_frame, text="Select player to transfer out:").pack(anchor=tk.W)
        
        self.out_listbox = tk.Listbox(out_frame, height=6)
        self.out_listbox.pack(fill=tk.X, pady=(5, 0))
        
        # Populate with current team players
        for player_id in self.team.get_all_players():
            player_name = self.fpl_manager.get_player_name(player_id)
            self.out_listbox.insert(tk.END, f"{player_name} ({player_id})")
        
        # Player in selection
        in_frame = ttk.LabelFrame(self.dialog, text="Transfer In", padding=10)
        in_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(in_frame, text="Select player to transfer in:").pack(anchor=tk.W)
        
        # Search for player in
        search_frame = ttk.Frame(in_frame)
        search_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=20)
        self.search_entry.pack(side=tk.LEFT, padx=(5, 0))
        self.search_entry.bind("<KeyRelease>", self._on_search_changed)
        
        ttk.Button(search_frame, text="Search", command=self._search_players).pack(side=tk.LEFT, padx=(5, 0))
        
        # Results listbox
        self.in_listbox = tk.Listbox(in_frame, height=6)
        self.in_listbox.pack(fill=tk.X, pady=(5, 0))
        
        # Reason
        reason_frame = ttk.Frame(self.dialog)
        reason_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(reason_frame, text="Reason (optional):").pack(anchor=tk.W)
        self.reason_entry = ttk.Entry(reason_frame, width=50)
        self.reason_entry.pack(fill=tk.X, pady=(5, 0))
        
        # Buttons
        button_frame = ttk.Frame(self.dialog)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Add Transfer", command=self._add_transfer).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=self._cancel).pack(side=tk.LEFT, padx=5)
    
    def _on_search_changed(self, event=None):
        """Handle search text change"""
        self.after(500, self._search_players)
    
    def _search_players(self):
        """Search for players to transfer in"""
        search_term = self.search_var.get().strip().lower()
        
        if not search_term:
            self.in_listbox.delete(0, tk.END)
            return
        
        # Clear existing results
        self.in_listbox.delete(0, tk.END)
        
        try:
            # Get all players
            positions = ["GK", "DEF", "MID", "FWD"]
            all_players = []
            for pos in positions:
                players = self.fpl_manager.get_players_by_position(pos)
                all_players.extend(players)
            
            # Filter by search term
            matching_players = []
            for player in all_players:
                name = f"{player.get('first_name', '')} {player.get('second_name', '')}".strip().lower()
                if search_term in name:
                    matching_players.append(player)
            
            # Add matching players to results
            for player in matching_players[:20]:  # Limit to 20 results
                player_id = player.get('id')
                name = f"{player.get('first_name', '')} {player.get('second_name', '')}".strip()
                team_name = self.fpl_manager.get_team_name(player.get('team', 0))
                
                # Position mapping
                position_map = {1: 'GK', 2: 'DEF', 3: 'MID', 4: 'FWD'}
                position = position_map.get(player.get('element_type'), 'UNKNOWN')
                
                cost = f"£{player.get('now_cost', 0) / 10:.1f}m"
                
                self.in_listbox.insert(tk.END, f"{name} ({team_name}, {position}, {cost})", str(player_id))
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to search players: {e}")
    
    def _add_transfer(self):
        """Add the transfer"""
        # Get selected players
        out_selection = self.out_listbox.curselection()
        in_selection = self.in_listbox.curselection()
        
        if not out_selection:
            messagebox.showwarning("No Selection", "Please select a player to transfer out.")
            return
        
        if not in_selection:
            messagebox.showwarning("No Selection", "Please select a player to transfer in.")
            return
        
        # Get player IDs
        out_text = self.out_listbox.get(out_selection[0])
        in_text = self.in_listbox.get(in_selection[0])
        
        try:
            player_out_id = int(out_text.split('(')[-1].split(')')[0])
            player_in_id = int(in_text.split('(')[-1].split(')')[0])
        except:
            messagebox.showerror("Error", "Could not identify selected players.")
            return
        
        # Get reason
        reason = self.reason_entry.get().strip()
        
        # Create transfer
        transfer = Transfer(
            gameweek=self.gameweek,
            player_out=player_out_id,
            player_in=player_in_id,
            cost=0,  # TODO: Calculate actual cost
            reason=reason
        )
        
        self.result = transfer
        self.dialog.destroy()
    
    def _cancel(self):
        """Cancel the dialog"""
        self.dialog.destroy()
