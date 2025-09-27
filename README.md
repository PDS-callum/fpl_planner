# FPL Team Planner

A comprehensive Fantasy Premier League team planning tool built with Python and tkinter.

## Features

### 🏆 Team Management
- **Team Builder**: Select players from all Premier League teams
- **Position Management**: Proper squad composition (2 GKs, 5 DEFs, 5 MIDs, 3 FWDs)
- **Budget Tracking**: Monitor your team's cost against the £100m budget
- **Team Storage**: Save and load multiple team configurations

### 📊 Transfer Planning
- **Future Transfers**: Plan transfers for upcoming gameweeks
- **Transfer History**: Track all planned changes
- **Cost Analysis**: Calculate transfer costs and budget impact
- **Reason Tracking**: Add notes for each transfer decision

### 📈 Analysis & Insights
- **Fixture Analysis**: Identify teams with easy or difficult fixture runs
- **Team Form**: Analyze recent performance and trends
- **Player Analysis**: Get insights on player performance and upcoming fixtures
- **Difficulty Ratings**: FPL's official difficulty ratings for each fixture

### 💾 Data Management
- **Auto-save**: Automatic saving of your teams and settings
- **Backup & Restore**: Create backups of your data
- **Import/Export**: Share teams with other users
- **Team Manager**: Organize and manage multiple saved teams

## Installation

### Option 1: Run from Source
1. Clone this repository
2. Install Python 3.8 or higher
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python main.py
   ```

### Option 2: Use Executable
1. Download `FPL_Team_Planner.exe` from the releases
2. Double-click to run (no installation required)

### Option 3: Build from Source
1. Clone this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install pyinstaller
   ```
3. Build executable:
   ```bash
   python build_exe.py
   ```

## Usage

### Getting Started
1. **Launch the application**
2. **Create a new team** or **load an existing one**
3. **Build your squad** using the Team Builder tab
4. **Plan transfers** using the Transfer Planner tab
5. **Analyze fixtures** using the Analysis tab
6. **Save your team** for future use

### Team Builder
- Filter players by position and team
- Add players to your squad (double-click or use "Add to Team" button)
- Remove players by double-clicking them in your team list
- Monitor your budget and squad composition

### Transfer Planner
- Select a gameweek to plan transfers for
- Choose players to transfer out and in
- Add reasons for your transfer decisions
- View all planned transfers in the list

### Analysis View
- **Fixture Runs**: Find teams with multiple easy games
- **Difficult Runs**: Identify teams with tough schedules
- **Team Form**: Analyze recent performance
- **Player Analysis**: Get insights on your players' upcoming fixtures

### Team Manager
- View all saved teams
- Load, delete, rename, or duplicate teams
- See detailed information about each team
- Organize your team collection

## Data Sources

The application uses the official Fantasy Premier League API:
- Player data, prices, and statistics
- Fixture information and difficulty ratings
- Team information and standings
- Current gameweek and event data

## File Structure

```
fpl_planner/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── build_exe.py           # Build script for executable
├── README.md              # This file
├── src/
│   ├── data/              # Data management
│   │   ├── fpl_api.py     # FPL API integration
│   │   └── storage.py     # Data persistence
│   ├── models/            # Data models
│   │   ├── player.py      # Player data model
│   │   ├── team.py        # Team data model
│   │   ├── fixture.py     # Fixture data model
│   │   └── user_team.py   # User team model
│   ├── gui/               # User interface
│   │   ├── main_window.py # Main application window
│   │   ├── team_builder.py # Team building interface
│   │   ├── transfer_planner.py # Transfer planning interface
│   │   ├── analysis_view.py # Analysis display
│   │   └── team_manager.py # Team management interface
│   ├── analysis/          # Analysis engine
│   │   └── fixture_analyzer.py # Fixture analysis
│   └── utils/             # Utilities
│       └── logger.py      # Logging configuration
├── data/                  # User data storage
├── logs/                  # Application logs
└── dist/                  # Built executables
```

## Requirements

- Python 3.8 or higher
- Internet connection (for FPL API data)
- Windows, macOS, or Linux

## Dependencies

- `requests` - HTTP requests for FPL API
- `tkinter` - GUI framework (included with Python)
- `pandas` - Data manipulation
- `numpy` - Numerical operations
- `matplotlib` - Data visualization
- `seaborn` - Statistical visualization
- `python-dateutil` - Date handling

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This tool is not affiliated with the official Fantasy Premier League. It uses the public FPL API for data. Always verify information with official sources.

## Support

For issues, questions, or feature requests, please open an issue on GitHub.

## Changelog

### Version 1.0.0
- Initial release
- Team building and management
- Transfer planning
- Fixture analysis
- Data persistence
- Executable packaging
