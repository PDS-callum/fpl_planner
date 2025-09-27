"""
Analysis View GUI component
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict, Any, Optional
import logging

from ..models.user_team import UserTeam
from ..analysis.fixture_analyzer import FixtureAnalyzer

class AnalysisViewFrame(ttk.Frame):
    """Frame for displaying various analyses"""
    
    def __init__(self, parent, fpl_manager, main_window):
        super().__init__(parent)
        self.fpl_manager = fpl_manager
        self.main_window = main_window
        self.logger = logging.getLogger(__name__)
        
        # Current team
        self.current_team: Optional[UserTeam] = None
        
        # Analysis engine
        self.analyzer = FixtureAnalyzer(fpl_manager)
        
        # Setup UI
        self._create_widgets()
    
    def _create_widgets(self):
        """Create the analysis view widgets"""
        # Main container
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Top controls
        controls_frame = ttk.Frame(main_frame)
        controls_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Analysis type selector
        ttk.Label(controls_frame, text="Analysis Type:").pack(side=tk.LEFT)
        self.analysis_type_var = tk.StringVar(value="fixture_runs")
        analysis_combo = ttk.Combobox(controls_frame, textvariable=self.analysis_type_var,
                                    values=["fixture_runs", "difficult_runs", "team_form", "player_analysis"],
                                    state="readonly", width=15)
        analysis_combo.pack(side=tk.LEFT, padx=(5, 0))
        analysis_combo.bind("<<ComboboxSelected>>", self._on_analysis_type_changed)
        
        # Gameweek range
        ttk.Label(controls_frame, text="Gameweeks:").pack(side=tk.LEFT, padx=(20, 0))
        self.gw_start_var = tk.StringVar(value="1")
        self.gw_end_var = tk.StringVar(value="10")
        
        ttk.Spinbox(controls_frame, from_=1, to=38, textvariable=self.gw_start_var, width=5).pack(side=tk.LEFT, padx=(5, 0))
        ttk.Label(controls_frame, text="to").pack(side=tk.LEFT, padx=(5, 0))
        ttk.Spinbox(controls_frame, from_=1, to=38, textvariable=self.gw_end_var, width=5).pack(side=tk.LEFT, padx=(5, 0))
        
        # Refresh button
        ttk.Button(controls_frame, text="Refresh Analysis", command=self._refresh_analysis).pack(side=tk.LEFT, padx=(20, 0))
        
        # Analysis display area
        self.analysis_frame = ttk.Frame(main_frame)
        self.analysis_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create initial analysis display
        self._create_fixture_runs_display()
    
    def _create_fixture_runs_display(self):
        """Create fixture runs analysis display"""
        # Clear existing widgets
        for widget in self.analysis_frame.winfo_children():
            widget.destroy()
        
        # Create treeview for fixture runs
        columns = ("Team", "Easy Fixtures", "Total Fixtures", "Fixture Details")
        self.analysis_tree = ttk.Treeview(self.analysis_frame, columns=columns, show="headings", height=20)
        
        # Configure columns
        self.analysis_tree.heading("Team", text="Team")
        self.analysis_tree.heading("Easy Fixtures", text="Easy Fixtures")
        self.analysis_tree.heading("Total Fixtures", text="Total Fixtures")
        self.analysis_tree.heading("Fixture Details", text="Fixture Details")
        
        self.analysis_tree.column("Team", width=150)
        self.analysis_tree.column("Easy Fixtures", width=100)
        self.analysis_tree.column("Total Fixtures", width=100)
        self.analysis_tree.column("Fixture Details", width=300)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.analysis_frame, orient=tk.VERTICAL, command=self.analysis_tree.yview)
        self.analysis_tree.configure(yscrollcommand=scrollbar.set)
        
        self.analysis_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def _create_difficult_runs_display(self):
        """Create difficult runs analysis display"""
        # Clear existing widgets
        for widget in self.analysis_frame.winfo_children():
            widget.destroy()
        
        # Create treeview for difficult runs
        columns = ("Team", "Hard Fixtures", "Total Fixtures", "Fixture Details")
        self.analysis_tree = ttk.Treeview(self.analysis_frame, columns=columns, show="headings", height=20)
        
        # Configure columns
        self.analysis_tree.heading("Team", text="Team")
        self.analysis_tree.heading("Hard Fixtures", text="Hard Fixtures")
        self.analysis_tree.heading("Total Fixtures", text="Total Fixtures")
        self.analysis_tree.heading("Fixture Details", text="Fixture Details")
        
        self.analysis_tree.column("Team", width=150)
        self.analysis_tree.column("Hard Fixtures", width=100)
        self.analysis_tree.column("Total Fixtures", width=100)
        self.analysis_tree.column("Fixture Details", width=300)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.analysis_frame, orient=tk.VERTICAL, command=self.analysis_tree.yview)
        self.analysis_tree.configure(yscrollcommand=scrollbar.set)
        
        self.analysis_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def _create_team_form_display(self):
        """Create team form analysis display"""
        # Clear existing widgets
        for widget in self.analysis_frame.winfo_children():
            widget.destroy()
        
        # Create treeview for team form
        columns = ("Team", "Form", "Rating", "Goals Scored", "Goals Conceded", "Clean Sheets", "Notes")
        self.analysis_tree = ttk.Treeview(self.analysis_frame, columns=columns, show="headings", height=20)
        
        # Configure columns
        self.analysis_tree.heading("Team", text="Team")
        self.analysis_tree.heading("Form", text="Form")
        self.analysis_tree.heading("Rating", text="Rating")
        self.analysis_tree.heading("Goals Scored", text="Goals Scored")
        self.analysis_tree.heading("Goals Conceded", text="Goals Conceded")
        self.analysis_tree.heading("Clean Sheets", text="Clean Sheets")
        self.analysis_tree.heading("Notes", text="Notes")
        
        self.analysis_tree.column("Team", width=120)
        self.analysis_tree.column("Form", width=80)
        self.analysis_tree.column("Rating", width=80)
        self.analysis_tree.column("Goals Scored", width=100)
        self.analysis_tree.column("Goals Conceded", width=100)
        self.analysis_tree.column("Clean Sheets", width=100)
        self.analysis_tree.column("Notes", width=200)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.analysis_frame, orient=tk.VERTICAL, command=self.analysis_tree.yview)
        self.analysis_tree.configure(yscrollcommand=scrollbar.set)
        
        self.analysis_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def _create_player_analysis_display(self):
        """Create player analysis display"""
        # Clear existing widgets
        for widget in self.analysis_frame.winfo_children():
            widget.destroy()
        
        # Create treeview for player analysis
        columns = ("Player", "Team", "Position", "Recommendation", "Expected Points", "Insights")
        self.analysis_tree = ttk.Treeview(self.analysis_frame, columns=columns, show="headings", height=20)
        
        # Configure columns
        self.analysis_tree.heading("Player", text="Player")
        self.analysis_tree.heading("Team", text="Team")
        self.analysis_tree.heading("Position", text="Position")
        self.analysis_tree.heading("Recommendation", text="Recommendation")
        self.analysis_tree.heading("Expected Points", text="Expected Points")
        self.analysis_tree.heading("Insights", text="Insights")
        
        self.analysis_tree.column("Player", width=150)
        self.analysis_tree.column("Team", width=100)
        self.analysis_tree.column("Position", width=80)
        self.analysis_tree.column("Recommendation", width=100)
        self.analysis_tree.column("Expected Points", width=120)
        self.analysis_tree.column("Insights", width=200)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.analysis_frame, orient=tk.VERTICAL, command=self.analysis_tree.yview)
        self.analysis_tree.configure(yscrollcommand=scrollbar.set)
        
        self.analysis_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def _on_analysis_type_changed(self, event=None):
        """Handle analysis type change"""
        analysis_type = self.analysis_type_var.get()
        
        if analysis_type == "fixture_runs":
            self._create_fixture_runs_display()
        elif analysis_type == "difficult_runs":
            self._create_difficult_runs_display()
        elif analysis_type == "team_form":
            self._create_team_form_display()
        elif analysis_type == "player_analysis":
            self._create_player_analysis_display()
        
        self._refresh_analysis()
    
    def _refresh_analysis(self):
        """Refresh the current analysis"""
        analysis_type = self.analysis_type_var.get()
        
        try:
            # Get gameweek range
            gw_start = int(self.gw_start_var.get())
            gw_end = int(self.gw_end_var.get())
            gameweeks = list(range(gw_start, gw_end + 1))
            
            # Clear existing data
            for item in self.analysis_tree.get_children():
                self.analysis_tree.delete(item)
            
            if analysis_type == "fixture_runs":
                self._refresh_fixture_runs(gameweeks)
            elif analysis_type == "difficult_runs":
                self._refresh_difficult_runs(gameweeks)
            elif analysis_type == "team_form":
                self._refresh_team_form()
            elif analysis_type == "player_analysis":
                self._refresh_player_analysis(gameweeks)
        
        except Exception as e:
            self.logger.error(f"Failed to refresh analysis: {e}")
            messagebox.showerror("Error", f"Failed to refresh analysis: {e}")
    
    def _refresh_fixture_runs(self, gameweeks: List[int]):
        """Refresh fixture runs analysis"""
        try:
            good_runs = self.analyzer.find_fixture_runs(gameweeks, min_easy_fixtures=3)
            
            for run in good_runs:
                team_name = run['team_name']
                easy_fixtures = run['easy_fixtures']
                total_fixtures = run['total_fixtures']
                
                # Create fixture details string
                fixture_details = []
                for fixture in run['fixture_details']:
                    details = f"GW{fixture.gameweek}: {fixture.opponent_name} ({'H' if fixture.is_home else 'A'})"
                    fixture_details.append(details)
                
                fixture_details_str = "; ".join(fixture_details)
                
                self.analysis_tree.insert("", tk.END, values=(
                    team_name,
                    easy_fixtures,
                    total_fixtures,
                    fixture_details_str
                ))
        
        except Exception as e:
            self.logger.error(f"Failed to refresh fixture runs: {e}")
    
    def _refresh_difficult_runs(self, gameweeks: List[int]):
        """Refresh difficult runs analysis"""
        try:
            difficult_runs = self.analyzer.find_difficult_runs(gameweeks, min_hard_fixtures=3)
            
            for run in difficult_runs:
                team_name = run['team_name']
                hard_fixtures = run['hard_fixtures']
                total_fixtures = run['total_fixtures']
                
                # Create fixture details string
                fixture_details = []
                for fixture in run['fixture_details']:
                    details = f"GW{fixture.gameweek}: {fixture.opponent_name} ({'H' if fixture.is_home else 'A'})"
                    fixture_details.append(details)
                
                fixture_details_str = "; ".join(fixture_details)
                
                self.analysis_tree.insert("", tk.END, values=(
                    team_name,
                    hard_fixtures,
                    total_fixtures,
                    fixture_details_str
                ))
        
        except Exception as e:
            self.logger.error(f"Failed to refresh difficult runs: {e}")
    
    def _refresh_team_form(self):
        """Refresh team form analysis"""
        try:
            teams = self.fpl_manager.get_teams()
            
            for team in teams:
                team_id = team.get('id')
                team_name = team.get('name')
                
                form_analysis = self.analyzer.analyze_team_form(team_id)
                
                self.analysis_tree.insert("", tk.END, values=(
                    team_name,
                    form_analysis.recent_form,
                    f"{form_analysis.form_rating:.2f}",
                    f"{form_analysis.goals_scored_avg:.1f}",
                    f"{form_analysis.goals_conceded_avg:.1f}",
                    form_analysis.clean_sheets_recent,
                    "; ".join(form_analysis.analysis_notes)
                ))
        
        except Exception as e:
            self.logger.error(f"Failed to refresh team form: {e}")
    
    def _refresh_player_analysis(self, gameweeks: List[int]):
        """Refresh player analysis"""
        if not self.current_team:
            return
        
        try:
            for player_id in self.current_team.get_all_players():
                player_analysis = self.analyzer.analyze_player_fixtures(player_id, gameweeks)
                
                player_name = player_analysis.player_name
                team_name = self.fpl_manager.get_team_name(player_analysis.team_id)
                position = player_analysis.position
                recommendation = player_analysis.overall_recommendation
                expected_points = f"{player_analysis.expected_points_range[0]:.1f}-{player_analysis.expected_points_range[1]:.1f}"
                insights = "; ".join(player_analysis.key_insights)
                
                self.analysis_tree.insert("", tk.END, values=(
                    player_name,
                    team_name,
                    position,
                    recommendation,
                    expected_points,
                    insights
                ))
        
        except Exception as e:
            self.logger.error(f"Failed to refresh player analysis: {e}")
    
    def on_team_changed(self, team: Optional[UserTeam]):
        """Handle team change event"""
        self.current_team = team
        if self.analysis_type_var.get() == "player_analysis":
            self._refresh_analysis()
    
    def refresh_data(self):
        """Refresh all data"""
        self._refresh_analysis()
