#!/usr/bin/env python3
"""
FPL Team Planner - Main Application Entry Point
A comprehensive Fantasy Premier League team planning tool
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
from pathlib import Path

# Add the current directory to Python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.gui.main_window import MainWindow
from src.data.fpl_api import FPLDataManager
from src.utils.logger import setup_logger

def main():
    """Main application entry point"""
    try:
        # Setup logging
        logger = setup_logger()
        logger.info("Starting FPL Team Planner application")
        
        # Initialize FPL data manager
        fpl_manager = FPLDataManager()
        
        # Create and run the main application window
        root = tk.Tk()
        app = MainWindow(root, fpl_manager)
        
        # Center the window on screen
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
        
        root.mainloop()
        
    except Exception as e:
        logger.error(f"Application error: {e}")
        messagebox.showerror("Error", f"Application failed to start: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
