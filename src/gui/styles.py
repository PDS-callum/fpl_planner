"""
Modern styling and themes for FPL Team Planner
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, Any

class ModernStyles:
    """Modern styling configuration for the application"""
    
    # Color schemes
    COLORS = {
        'light': {
            'primary': '#2E86AB',      # Blue
            'secondary': '#A23B72',    # Purple
            'accent': '#F18F01',       # Orange
            'success': '#C73E1D',      # Red
            'background': '#FFFFFF',   # White
            'surface': '#F8F9FA',      # Light gray
            'text': '#212529',         # Dark gray
            'text_secondary': '#6C757D', # Medium gray
            'border': '#DEE2E6',       # Light border
            'hover': '#E9ECEF',        # Hover background
        },
        'dark': {
            'primary': '#4A90E2',      # Light blue
            'secondary': '#B19CD9',    # Light purple
            'accent': '#FFB347',       # Light orange
            'success': '#FF6B6B',      # Light red
            'background': '#1E1E1E',   # Dark background
            'surface': '#2D2D2D',      # Dark surface
            'text': '#FFFFFF',         # White text
            'text_secondary': '#B0B0B0', # Light gray
            'border': '#404040',       # Dark border
            'hover': '#3A3A3A',        # Dark hover
        }
    }
    
    # Fonts
    FONTS = {
        'title': ('Segoe UI', 16, 'bold'),
        'heading': ('Segoe UI', 12, 'bold'),
        'subheading': ('Segoe UI', 10, 'bold'),
        'body': ('Segoe UI', 9),
        'small': ('Segoe UI', 8),
        'monospace': ('Consolas', 9),
    }
    
    @classmethod
    def configure_theme(cls, root: tk.Tk, theme: str = 'light'):
        """Configure the overall theme for the application"""
        colors = cls.COLORS[theme]
        
        # Configure root window
        root.configure(bg=colors['background'])
        
        # Configure ttk styles
        style = ttk.Style()
        
        # Set theme
        if theme == 'dark':
            style.theme_use('clam')
        
        # Configure styles
        cls._configure_button_styles(style, colors)
        cls._configure_frame_styles(style, colors)
        cls._configure_treeview_styles(style, colors)
        cls._configure_entry_styles(style, colors)
        cls._configure_combobox_styles(style, colors)
        cls._configure_notebook_styles(style, colors)
        cls._configure_label_styles(style, colors)
    
    @classmethod
    def _configure_button_styles(cls, style: ttk.Style, colors: Dict[str, str]):
        """Configure button styles"""
        # Primary button
        style.configure('Primary.TButton',
                       background=colors['primary'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=cls.FONTS['body'])
        
        style.map('Primary.TButton',
                 background=[('active', cls._lighten_color(colors['primary'])),
                           ('pressed', cls._darken_color(colors['primary']))])
        
        # Secondary button
        style.configure('Secondary.TButton',
                       background=colors['surface'],
                       foreground=colors['text'],
                       borderwidth=1,
                       focuscolor='none',
                       font=cls.FONTS['body'])
        
        style.map('Secondary.TButton',
                 background=[('active', colors['hover']),
                           ('pressed', cls._darken_color(colors['surface']))])
        
        # Success button
        style.configure('Success.TButton',
                       background=colors['success'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=cls.FONTS['body'])
        
        # Accent button
        style.configure('Accent.TButton',
                       background=colors['accent'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=cls.FONTS['body'])
    
    @classmethod
    def _configure_frame_styles(cls, style: ttk.Style, colors: Dict[str, str]):
        """Configure frame styles"""
        # Card frame (elevated appearance)
        style.configure('Card.TFrame',
                       background=colors['surface'],
                       borderwidth=1,
                       relief='solid')
        
        # Primary frame
        style.configure('Primary.TFrame',
                       background=colors['primary'],
                       borderwidth=0)
        
        # Surface frame
        style.configure('Surface.TFrame',
                       background=colors['surface'],
                       borderwidth=0)
    
    @classmethod
    def _configure_treeview_styles(cls, style: ttk.Style, colors: Dict[str, str]):
        """Configure treeview styles"""
        # Main treeview
        style.configure('Modern.Treeview',
                       background=colors['background'],
                       foreground=colors['text'],
                       fieldbackground=colors['background'],
                       borderwidth=1,
                       font=cls.FONTS['body'])
        
        # Treeview headings
        style.configure('Modern.Treeview.Heading',
                       background=colors['surface'],
                       foreground=colors['text'],
                       borderwidth=1,
                       font=cls.FONTS['subheading'])
        
        # Treeview selection
        style.map('Modern.Treeview',
                 background=[('selected', colors['primary'])],
                 foreground=[('selected', 'white')])
    
    @classmethod
    def _configure_entry_styles(cls, style: ttk.Style, colors: Dict[str, str]):
        """Configure entry styles"""
        style.configure('Modern.TEntry',
                       fieldbackground=colors['background'],
                       foreground=colors['text'],
                       borderwidth=1,
                       insertcolor=colors['text'],
                       font=cls.FONTS['body'])
        
        style.map('Modern.TEntry',
                 focuscolor=[('!focus', colors['border'])],
                 bordercolor=[('focus', colors['primary'])])
    
    @classmethod
    def _configure_combobox_styles(cls, style: ttk.Style, colors: Dict[str, str]):
        """Configure combobox styles"""
        style.configure('Modern.TCombobox',
                       fieldbackground=colors['background'],
                       foreground=colors['text'],
                       borderwidth=1,
                       font=cls.FONTS['body'])
        
        style.map('Modern.TCombobox',
                 focuscolor=[('!focus', colors['border'])],
                 bordercolor=[('focus', colors['primary'])])
    
    @classmethod
    def _configure_notebook_styles(cls, style: ttk.Style, colors: Dict[str, str]):
        """Configure notebook styles"""
        style.configure('Modern.TNotebook',
                       background=colors['background'],
                       borderwidth=0)
        
        style.configure('Modern.TNotebook.Tab',
                       background=colors['surface'],
                       foreground=colors['text_secondary'],
                       borderwidth=1,
                       padding=[20, 10],
                       font=cls.FONTS['body'])
        
        style.map('Modern.TNotebook.Tab',
                 background=[('selected', colors['background']),
                           ('active', colors['hover'])],
                 foreground=[('selected', colors['text']),
                           ('active', colors['text'])])
    
    @classmethod
    def _configure_label_styles(cls, style: ttk.Style, colors: Dict[str, str]):
        """Configure label styles"""
        # Title label
        style.configure('Title.TLabel',
                       background=colors['background'],
                       foreground=colors['text'],
                       font=cls.FONTS['title'])
        
        # Heading label
        style.configure('Heading.TLabel',
                       background=colors['background'],
                       foreground=colors['text'],
                       font=cls.FONTS['heading'])
        
        # Subheading label
        style.configure('Subheading.TLabel',
                       background=colors['background'],
                       foreground=colors['text'],
                       font=cls.FONTS['subheading'])
        
        # Body label
        style.configure('Body.TLabel',
                       background=colors['background'],
                       foreground=colors['text'],
                       font=cls.FONTS['body'])
        
        # Secondary label
        style.configure('Secondary.TLabel',
                       background=colors['background'],
                       foreground=colors['text_secondary'],
                       font=cls.FONTS['body'])
        
        # Success label
        style.configure('Success.TLabel',
                       background=colors['background'],
                       foreground=colors['success'],
                       font=cls.FONTS['body'])
        
        # Primary label
        style.configure('Primary.TLabel',
                       background=colors['background'],
                       foreground=colors['primary'],
                       font=cls.FONTS['body'])
    
    @classmethod
    def _lighten_color(cls, color: str, factor: float = 0.2) -> str:
        """Lighten a hex color by a factor"""
        # Simple color lightening - in a real app you'd use proper color manipulation
        if color.startswith('#'):
            color = color[1:]
        
        # Convert to RGB and lighten
        r = int(color[0:2], 16)
        g = int(color[2:4], 16)
        b = int(color[4:6], 16)
        
        r = min(255, int(r + (255 - r) * factor))
        g = min(255, int(g + (255 - g) * factor))
        b = min(255, int(b + (255 - b) * factor))
        
        return f"#{r:02x}{g:02x}{b:02x}"
    
    @classmethod
    def _darken_color(cls, color: str, factor: float = 0.2) -> str:
        """Darken a hex color by a factor"""
        if color.startswith('#'):
            color = color[1:]
        
        # Convert to RGB and darken
        r = int(color[0:2], 16)
        g = int(color[2:4], 16)
        b = int(color[4:6], 16)
        
        r = max(0, int(r * (1 - factor)))
        g = max(0, int(g * (1 - factor)))
        b = max(0, int(b * (1 - factor)))
        
        return f"#{r:02x}{g:02x}{b:02x}"

class ModernWidgets:
    """Helper class for creating modern-styled widgets"""
    
    @staticmethod
    def create_card_frame(parent, **kwargs) -> ttk.Frame:
        """Create a card-style frame with elevation"""
        frame = ttk.Frame(parent, style='Card.TFrame', **kwargs)
        return frame
    
    @staticmethod
    def create_primary_button(parent, text: str, command=None, **kwargs) -> ttk.Button:
        """Create a primary action button"""
        return ttk.Button(parent, text=text, command=command, 
                         style='Primary.TButton', **kwargs)
    
    @staticmethod
    def create_secondary_button(parent, text: str, command=None, **kwargs) -> ttk.Button:
        """Create a secondary button"""
        return ttk.Button(parent, text=text, command=command, 
                         style='Secondary.TButton', **kwargs)
    
    @staticmethod
    def create_success_button(parent, text: str, command=None, **kwargs) -> ttk.Button:
        """Create a success button"""
        return ttk.Button(parent, text=text, command=command, 
                         style='Success.TButton', **kwargs)
    
    @staticmethod
    def create_modern_entry(parent, **kwargs) -> ttk.Entry:
        """Create a modern-styled entry widget"""
        return ttk.Entry(parent, style='Modern.TEntry', **kwargs)
    
    @staticmethod
    def create_modern_combobox(parent, **kwargs) -> ttk.Combobox:
        """Create a modern-styled combobox"""
        return ttk.Combobox(parent, style='Modern.TCombobox', **kwargs)
    
    @staticmethod
    def create_modern_treeview(parent, **kwargs) -> ttk.Treeview:
        """Create a modern-styled treeview"""
        return ttk.Treeview(parent, style='Modern.Treeview', **kwargs)
    
    @staticmethod
    def create_title_label(parent, text: str, **kwargs) -> ttk.Label:
        """Create a title label"""
        return ttk.Label(parent, text=text, style='Title.TLabel', **kwargs)
    
    @staticmethod
    def create_heading_label(parent, text: str, **kwargs) -> ttk.Label:
        """Create a heading label"""
        return ttk.Label(parent, text=text, style='Heading.TLabel', **kwargs)
    
    @staticmethod
    def create_subheading_label(parent, text: str, **kwargs) -> ttk.Label:
        """Create a subheading label"""
        return ttk.Label(parent, text=text, style='Subheading.TLabel', **kwargs)
    
    @staticmethod
    def create_body_label(parent, text: str, **kwargs) -> ttk.Label:
        """Create a body text label"""
        return ttk.Label(parent, text=text, style='Body.TLabel', **kwargs)
    
    @staticmethod
    def create_secondary_label(parent, text: str, **kwargs) -> ttk.Label:
        """Create a secondary text label"""
        return ttk.Label(parent, text=text, style='Secondary.TLabel', **kwargs)
    
    @staticmethod
    def create_success_label(parent, text: str, **kwargs) -> ttk.Label:
        """Create a success text label"""
        return ttk.Label(parent, text=text, style='Success.TLabel', **kwargs)
    
    @staticmethod
    def create_primary_label(parent, text: str, **kwargs) -> ttk.Label:
        """Create a primary text label"""
        return ttk.Label(parent, text=text, style='Primary.TLabel', **kwargs)
