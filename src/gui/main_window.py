"""
Main application window for FPL Team Planner
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import logging
from typing import Optional, Dict, Any

from ..data.fpl_api import FPLDataManager
from ..data.storage import DataStorage
from ..models.user_team import UserTeam
from .team_builder import TeamBuilderFrame
from .transfer_planner import TransferPlannerFrame
from .analysis_view import AnalysisViewFrame
from .team_manager import TeamManagerFrame
from .styles import ModernStyles, ModernWidgets

class MainWindow:
    """Main application window"""
    
    def __init__(self, root: tk.Tk, fpl_manager: FPLDataManager):
        self.root = root
        self.fpl_manager = fpl_manager
        self.storage = DataStorage()
        self.logger = logging.getLogger(__name__)
        
        # Current team being worked on
        self.current_team: Optional[UserTeam] = None
        
        # Setup the main window
        self._setup_window()
        self._create_menu()
        self._create_widgets()
        self._load_settings()
        
        # Load default team if available
        self._load_default_team()
    
    def _setup_window(self):
        """Setup the main window properties"""
        self.root.title("FPL Team Planner")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 800)
        
        # Configure modern theme
        ModernStyles.configure_theme(self.root, 'light')
        
        # Configure grid weights
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
    
    def _create_menu(self):
        """Create the application menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Team", command=self._new_team)
        file_menu.add_command(label="Load Team", command=self._load_team)
        file_menu.add_command(label="Save Team", command=self._save_team)
        file_menu.add_command(label="Save Team As...", command=self._save_team_as)
        file_menu.add_separator()
        file_menu.add_command(label="Export Team", command=self._export_team)
        file_menu.add_command(label="Import Team", command=self._import_team)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self._on_closing)
        
        # Team menu
        team_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Team", menu=team_menu)
        team_menu.add_command(label="Team Manager", command=self._show_team_manager)
        team_menu.add_command(label="Clear Team", command=self._clear_team)
        team_menu.add_separator()
        team_menu.add_command(label="Validate Team", command=self._validate_team)
        
        # Analysis menu
        analysis_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Analysis", menu=analysis_menu)
        analysis_menu.add_command(label="Fixture Analysis", command=self._show_fixture_analysis)
        analysis_menu.add_command(label="Player Analysis", command=self._show_player_analysis)
        analysis_menu.add_command(label="Team Comparison", command=self._show_team_comparison)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Refresh Data", command=self._refresh_data)
        tools_menu.add_command(label="Settings", command=self._show_settings)
        tools_menu.add_separator()
        tools_menu.add_command(label="Backup Data", command=self._backup_data)
        tools_menu.add_command(label="Restore Data", command=self._restore_data)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self._show_about)
        help_menu.add_command(label="User Guide", command=self._show_user_guide)
    
    def _create_widgets(self):
        """Create the main widgets"""
        # Create main container with padding
        main_container = ttk.Frame(self.root, style='Surface.TFrame')
        main_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        
        # Create header
        self._create_header(main_container)
        
        # Create notebook for tabs with modern styling
        self.notebook = ttk.Notebook(main_container, style='Modern.TNotebook')
        self.notebook.grid(row=1, column=0, sticky="nsew", pady=(10, 0))
        
        # Create frames for each tab
        self.team_builder_frame = TeamBuilderFrame(self.notebook, self.fpl_manager, self)
        self.transfer_planner_frame = TransferPlannerFrame(self.notebook, self.fpl_manager, self)
        self.analysis_view_frame = AnalysisViewFrame(self.notebook, self.fpl_manager, self)
        self.team_manager_frame = TeamManagerFrame(self.notebook, self.storage, self)
        
        # Add tabs to notebook with icons
        self.notebook.add(self.team_builder_frame, text="🏗️ Team Builder")
        self.notebook.add(self.transfer_planner_frame, text="🔄 Transfer Planner")
        self.notebook.add(self.analysis_view_frame, text="📊 Analysis")
        self.notebook.add(self.team_manager_frame, text="📁 Team Manager")
        
        # Create modern status bar
        self._create_status_bar(main_container)
        
        # Bind events
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
    
    def _create_header(self, parent):
        """Create the application header"""
        header_frame = ModernWidgets.create_card_frame(parent)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        # Title and subtitle
        title_frame = ttk.Frame(header_frame, style='Surface.TFrame')
        title_frame.pack(fill=tk.X, padx=20, pady=15)
        
        title_label = ModernWidgets.create_title_label(title_frame, "FPL Team Planner")
        title_label.pack(anchor=tk.W)
        
        subtitle_label = ModernWidgets.create_secondary_label(title_frame, 
            "Build, analyze, and optimize your Fantasy Premier League team")
        subtitle_label.pack(anchor=tk.W, pady=(2, 0))
    
    def _create_status_bar(self, parent):
        """Create a modern status bar"""
        status_frame = ModernWidgets.create_card_frame(parent)
        status_frame.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        
        # Status content
        content_frame = ttk.Frame(status_frame, style='Surface.TFrame')
        content_frame.pack(fill=tk.X, padx=15, pady=10)
        
        # Left side - status
        left_frame = ttk.Frame(content_frame, style='Surface.TFrame')
        left_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.status_label = ModernWidgets.create_body_label(left_frame, "Ready")
        self.status_label.pack(side=tk.LEFT)
        
        # Right side - budget and info
        right_frame = ttk.Frame(content_frame, style='Surface.TFrame')
        right_frame.pack(side=tk.RIGHT)
        
        self.budget_label = ModernWidgets.create_primary_label(right_frame, "Budget: £100.0m")
        self.budget_label.pack(side=tk.RIGHT, padx=(10, 0))
    
    def _load_settings(self):
        """Load application settings"""
        settings = self.storage.load_settings()
        
        # Apply window size
        if 'window_size' in settings:
            size = settings['window_size']
            self.root.geometry(f"{size['width']}x{size['height']}")
        
        # Apply theme if available
        if 'theme' in settings:
            # TODO: Implement theme support
            pass
    
    def _save_settings(self):
        """Save application settings"""
        settings = {
            'window_size': {
                'width': self.root.winfo_width(),
                'height': self.root.winfo_height()
            },
            'last_team': self.current_team.team_name if self.current_team else None
        }
        self.storage.save_settings(settings)
    
    def _load_default_team(self):
        """Load the last used team if available"""
        settings = self.storage.load_settings()
        last_team = settings.get('last_team')
        
        if last_team:
            team = self.storage.load_user_team(last_team)
            if team:
                self.set_current_team(team)
                self.logger.info(f"Loaded last team: {last_team}")
    
    def set_current_team(self, team: UserTeam):
        """Set the current team being worked on"""
        self.current_team = team
        self._update_ui()
        self._notify_frames_team_changed()
    
    def _update_ui(self):
        """Update the UI to reflect current team state"""
        if self.current_team:
            # Update status
            self.status_label.config(text=f"📋 Team: {self.current_team.team_name}")
            self.budget_label.config(text=f"💰 Budget: £{self.current_team.current_budget:.1f}m")
            
            # Update window title
            self.root.title(f"FPL Team Planner - {self.current_team.team_name}")
        else:
            self.status_label.config(text="📋 No team loaded")
            self.budget_label.config(text="💰 Budget: £100.0m")
            self.root.title("FPL Team Planner")
    
    def _notify_frames_team_changed(self):
        """Notify all frames that the current team has changed"""
        if hasattr(self, 'team_builder_frame'):
            self.team_builder_frame.on_team_changed(self.current_team)
        if hasattr(self, 'transfer_planner_frame'):
            self.transfer_planner_frame.on_team_changed(self.current_team)
        if hasattr(self, 'analysis_view_frame'):
            self.analysis_view_frame.on_team_changed(self.current_team)
    
    def _on_tab_changed(self, event):
        """Handle tab change events"""
        selected_tab = self.notebook.select()
        tab_text = self.notebook.tab(selected_tab, "text")
        
        if tab_text == "Team Builder" and self.current_team:
            self.team_builder_frame.refresh_data()
        elif tab_text == "Transfer Planner" and self.current_team:
            self.transfer_planner_frame.refresh_data()
        elif tab_text == "Analysis" and self.current_team:
            self.analysis_view_frame.refresh_data()
    
    # Menu command handlers
    def _new_team(self):
        """Create a new team"""
        if self.current_team and not self._confirm_unsaved_changes():
            return
        
        team = UserTeam()
        self.set_current_team(team)
        self.logger.info("Created new team")
    
    def _load_team(self):
        """Load an existing team"""
        if self.current_team and not self._confirm_unsaved_changes():
            return
        
        team_names = self.storage.get_all_team_names()
        if not team_names:
            messagebox.showinfo("No Teams", "No saved teams found.")
            return
        
        # Show team selection dialog
        dialog = TeamSelectionDialog(self.root, team_names, "Load Team")
        if dialog.result:
            team = self.storage.load_user_team(dialog.result)
            if team:
                self.set_current_team(team)
                self.logger.info(f"Loaded team: {dialog.result}")
            else:
                messagebox.showerror("Error", f"Failed to load team: {dialog.result}")
    
    def _save_team(self):
        """Save the current team"""
        if not self.current_team:
            messagebox.showwarning("No Team", "No team to save.")
            return
        
        try:
            saved_name = self.storage.save_user_team(self.current_team)
            self.current_team.team_name = saved_name
            self._update_ui()
            messagebox.showinfo("Success", f"Team saved as: {saved_name}")
            self.logger.info(f"Saved team: {saved_name}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save team: {e}")
            self.logger.error(f"Failed to save team: {e}")
    
    def _save_team_as(self):
        """Save the current team with a new name"""
        if not self.current_team:
            messagebox.showwarning("No Team", "No team to save.")
            return
        
        name = tk.simpledialog.askstring("Save Team As", "Enter team name:")
        if name:
            try:
                saved_name = self.storage.save_user_team(self.current_team, name)
                self.current_team.team_name = saved_name
                self._update_ui()
                messagebox.showinfo("Success", f"Team saved as: {saved_name}")
                self.logger.info(f"Saved team as: {saved_name}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save team: {e}")
                self.logger.error(f"Failed to save team as {name}: {e}")
    
    def _export_team(self):
        """Export team to file"""
        if not self.current_team:
            messagebox.showwarning("No Team", "No team to export.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                import json
                with open(filename, 'w') as f:
                    json.dump(self.current_team.to_dict(), f, indent=2)
                messagebox.showinfo("Success", f"Team exported to: {filename}")
                self.logger.info(f"Exported team to: {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export team: {e}")
                self.logger.error(f"Failed to export team: {e}")
    
    def _import_team(self):
        """Import team from file"""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                import json
                with open(filename, 'r') as f:
                    team_data = json.load(f)
                
                team = UserTeam.from_dict(team_data)
                self.set_current_team(team)
                messagebox.showinfo("Success", f"Team imported from: {filename}")
                self.logger.info(f"Imported team from: {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to import team: {e}")
                self.logger.error(f"Failed to import team: {e}")
    
    def _show_team_manager(self):
        """Show the team manager tab"""
        self.notebook.select(self.team_manager_frame)
    
    def _clear_team(self):
        """Clear the current team"""
        if not self.current_team:
            return
        
        if messagebox.askyesno("Clear Team", "Are you sure you want to clear the current team?"):
            self.current_team = None
            self._update_ui()
            self._notify_frames_team_changed()
            self.logger.info("Cleared current team")
    
    def _validate_team(self):
        """Validate the current team"""
        if not self.current_team:
            messagebox.showwarning("No Team", "No team to validate.")
            return
        
        # TODO: Implement team validation
        messagebox.showinfo("Validation", "Team validation not yet implemented.")
    
    def _show_fixture_analysis(self):
        """Show fixture analysis"""
        self.notebook.select(self.analysis_view_frame)
        # TODO: Switch to fixture analysis tab within analysis view
    
    def _show_player_analysis(self):
        """Show player analysis"""
        self.notebook.select(self.analysis_view_frame)
        # TODO: Switch to player analysis tab within analysis view
    
    def _show_team_comparison(self):
        """Show team comparison"""
        self.notebook.select(self.analysis_view_frame)
        # TODO: Switch to team comparison tab within analysis view
    
    def _refresh_data(self):
        """Refresh FPL data"""
        try:
            self.fpl_manager.clear_cache()
            messagebox.showinfo("Success", "FPL data refreshed successfully.")
            self.logger.info("FPL data refreshed")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh data: {e}")
            self.logger.error(f"Failed to refresh data: {e}")
    
    def _show_settings(self):
        """Show settings dialog"""
        # TODO: Implement settings dialog
        messagebox.showinfo("Settings", "Settings dialog not yet implemented.")
    
    def _backup_data(self):
        """Backup application data"""
        try:
            timestamp = self.storage.backup_data()
            messagebox.showinfo("Success", f"Data backed up successfully. Timestamp: {timestamp}")
            self.logger.info(f"Data backed up: {timestamp}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to backup data: {e}")
            self.logger.error(f"Failed to backup data: {e}")
    
    def _restore_data(self):
        """Restore application data from backup"""
        # TODO: Implement backup selection dialog
        messagebox.showinfo("Restore", "Restore functionality not yet implemented.")
    
    def _show_about(self):
        """Show about dialog"""
        about_text = """
FPL Team Planner v1.0

A comprehensive Fantasy Premier League team planning tool.

Features:
- Team building and management
- Transfer planning
- Fixture analysis
- Player performance insights
- Data persistence

Built with Python and tkinter.
        """
        messagebox.showinfo("About FPL Team Planner", about_text)
    
    def _show_user_guide(self):
        """Show user guide"""
        # TODO: Implement user guide
        messagebox.showinfo("User Guide", "User guide not yet implemented.")
    
    def _confirm_unsaved_changes(self) -> bool:
        """Confirm if user wants to discard unsaved changes"""
        return messagebox.askyesno(
            "Unsaved Changes",
            "You have unsaved changes. Do you want to continue without saving?"
        )
    
    def _on_closing(self):
        """Handle application closing"""
        if self.current_team and not self._confirm_unsaved_changes():
            return
        
        self._save_settings()
        self.root.destroy()

class TeamSelectionDialog:
    """Dialog for selecting a team"""
    
    def __init__(self, parent, team_names: list, title: str):
        self.result = None
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x300")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (300 // 2)
        self.dialog.geometry(f"400x300+{x}+{y}")
        
        # Create widgets
        tk.Label(self.dialog, text=f"Select a team:", font=("Arial", 12)).pack(pady=10)
        
        # Listbox with scrollbar
        list_frame = tk.Frame(self.dialog)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.listbox = tk.Listbox(list_frame)
        scrollbar = tk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.listbox.yview)
        self.listbox.config(yscrollcommand=scrollbar.set)
        
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate listbox
        for name in team_names:
            self.listbox.insert(tk.END, name)
        
        # Buttons
        button_frame = tk.Frame(self.dialog)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="OK", command=self._ok_clicked).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancel", command=self._cancel_clicked).pack(side=tk.LEFT, padx=5)
        
        # Bind events
        self.listbox.bind("<Double-Button-1>", lambda e: self._ok_clicked())
        self.dialog.bind("<Return>", lambda e: self._ok_clicked())
        self.dialog.bind("<Escape>", lambda e: self._cancel_clicked())
        
        # Focus on listbox
        self.listbox.focus_set()
    
    def _ok_clicked(self):
        """Handle OK button click"""
        selection = self.listbox.curselection()
        if selection:
            self.result = self.listbox.get(selection[0])
        self.dialog.destroy()
    
    def _cancel_clicked(self):
        """Handle Cancel button click"""
        self.dialog.destroy()
