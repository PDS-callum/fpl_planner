# FPL Team Planner - Installation Guide

## Quick Start

### Method 1: Run from Source (Recommended for Development)
1. **Clone or download this repository**
2. **Install Python 3.8 or higher**
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the application:**
   ```bash
   python main.py
   ```

### Method 2: Build Executable
1. **Follow steps 1-3 from Method 1**
2. **Install PyInstaller:**
   ```bash
   pip install pyinstaller
   ```
3. **Build the executable:**
   ```bash
   python build_exe.py
   ```
4. **Run the executable:**
   ```bash
   dist/FPL_Team_Planner.exe
   ```

## Dependencies

The application requires these Python packages:
- `requests>=2.28.0` - For FPL API communication
- `pandas>=1.5.0` - Data manipulation
- `numpy>=1.21.0` - Numerical operations
- `matplotlib>=3.5.0` - Data visualization
- `seaborn>=0.11.0` - Statistical plots
- `python-dateutil>=2.8.0` - Date handling

**Note:** `tkinter` is included with Python by default.

## Troubleshooting

### Common Issues

#### 1. Dependencies Won't Install
If you get build errors during installation:
```bash
pip install --upgrade setuptools wheel
pip install -r requirements.txt
```

#### 2. "tkinter not found" Error
- **Windows**: Install Python from python.org (includes tkinter)
- **Linux**: Install python3-tk package
- **macOS**: Use Homebrew Python or python.org installer

#### 3. FPL API Connection Issues
- Check your internet connection
- The FPL API might be temporarily unavailable
- Try refreshing data from the Tools menu

#### 4. Build Executable Fails
- Make sure PyInstaller is installed: `pip install pyinstaller`
- Try building with verbose output: `pyinstaller --onefile main.py`
- Check the PyInstaller logs in the console

### System Requirements

- **Operating System**: Windows 10+, macOS 10.14+, or Linux
- **Python**: 3.8 or higher
- **RAM**: 512MB minimum, 1GB recommended
- **Storage**: 50MB for source, 200MB for built executable
- **Internet**: Required for FPL data (first run and updates)

### First Run

1. **The application will create these directories:**
   - `data/` - Your saved teams
   - `logs/` - Application logs

2. **First startup may take longer due to:**
   - FPL data download
   - GUI initialization

3. **You can start using the app immediately:**
   - Create a new team or load sample data
   - Build your squad in the Team Builder tab
   - Plan transfers in the Transfer Planner tab
   - Analyze fixtures in the Analysis tab

### Performance Tips

- **Large datasets**: The app caches FPL data for 5 minutes
- **Memory usage**: Close unused tabs if running multiple teams
- **Startup time**: Keep the app running to avoid reload delays

### Data Storage

- **Teams**: Stored in `data/user_teams.json`
- **Settings**: Stored in `data/settings.json`
- **Backups**: Created in `backups/` directory
- **Logs**: Rotated daily in `logs/` directory

### Getting Help

1. **Check the application logs** in the `logs/` directory
2. **Use the refresh data feature** from Tools menu
3. **Create a backup** before making major changes
4. **Restart the application** if it becomes unresponsive

### Development Setup

If you want to modify the code:

1. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install in development mode:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run tests:**
   ```bash
   python -m pytest  # If you add tests
   ```

4. **Build for distribution:**
   ```bash
   python build_exe.py
   ```

### License

This project is licensed under the MIT License - see LICENSE.txt for details.
