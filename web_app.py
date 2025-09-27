#!/usr/bin/env python3
"""
Modern Web-based FPL Team Planner
A beautiful, responsive web application for Fantasy Premier League team planning
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.data.fpl_api import FPLDataManager
from src.data.storage import DataStorage
from src.models.user_team import UserTeam
from src.analysis.fixture_analyzer import FixtureAnalyzer

app = Flask(__name__)
CORS(app)

# Initialize managers
fpl_manager = FPLDataManager()
storage = DataStorage()
analyzer = FixtureAnalyzer(fpl_manager)

@app.route('/')
def index():
    """Serve the main application page"""
    return render_template('index.html')

@app.route('/api/players')
def get_players():
    """Get all players with optional filtering"""
    position = request.args.get('position', 'ALL')
    team = request.args.get('team', 'ALL')
    
    try:
        if position == 'ALL':
            positions = ['GK', 'DEF', 'MID', 'FWD']
            players = []
            for pos in positions:
                players.extend(fpl_manager.get_players_by_position(pos))
        else:
            players = fpl_manager.get_players_by_position(position)
        
        # Filter by team if specified
        if team != 'ALL':
            teams = fpl_manager.get_teams()
            team_id = None
            for t in teams:
                if t.get('name') == team:
                    team_id = t.get('id')
                    break
            
            if team_id:
                players = [p for p in players if p.get('team') == team_id]
        
        # Add team names and format data
        for player in players:
            player['team_name'] = fpl_manager.get_team_name(player.get('team', 0))
            player['position_name'] = {1: 'GK', 2: 'DEF', 3: 'MID', 4: 'FWD'}.get(player.get('element_type'), 'UNKNOWN')
            player['cost_millions'] = player.get('now_cost', 0) / 10.0
        
        return jsonify(players)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/teams')
def get_teams():
    """Get all Premier League teams"""
    try:
        teams = fpl_manager.get_teams()
        return jsonify(teams)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/user-teams')
def get_user_teams():
    """Get all saved user teams"""
    try:
        team_names = storage.get_all_team_names()
        teams = []
        for name in team_names:
            team = storage.load_user_team(name)
            if team:
                teams.append({
                    'name': name,
                    'created_at': team.created_at.isoformat(),
                    'last_modified': team.last_modified.isoformat(),
                    'player_count': len(team.get_all_players()),
                    'transfer_count': len(team.planned_transfers),
                    'budget': team.current_budget
                })
        return jsonify(teams)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/user-teams/<team_name>')
def get_user_team(team_name):
    """Get a specific user team"""
    try:
        team = storage.load_user_team(team_name)
        if team:
            # Add player names
            team_data = team.to_dict()
            for player_id in team.get_all_players():
                player_name = fpl_manager.get_player_name(player_id)
                # Add player name to the data structure
            return jsonify(team_data)
        else:
            return jsonify({'error': 'Team not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/user-teams', methods=['POST'])
def save_user_team():
    """Save a user team"""
    try:
        data = request.json
        team = UserTeam.from_dict(data)
        saved_name = storage.save_user_team(team)
        return jsonify({'success': True, 'name': saved_name})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/fixture-runs')
def get_fixture_runs():
    """Get teams with good fixture runs"""
    try:
        gw_start = int(request.args.get('start', 1))
        gw_end = int(request.args.get('end', 10))
        gameweeks = list(range(gw_start, gw_end + 1))
        
        good_runs = analyzer.find_fixture_runs(gameweeks, min_easy_fixtures=3)
        return jsonify(good_runs)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/team-form')
def get_team_form():
    """Get team form analysis"""
    try:
        teams = fpl_manager.get_teams()
        form_data = []
        
        for team in teams:
            team_id = team.get('id')
            form_analysis = analyzer.analyze_team_form(team_id)
            form_data.append({
                'team_id': team_id,
                'team_name': team.get('name'),
                'recent_form': form_analysis.recent_form,
                'form_rating': form_analysis.form_rating,
                'goals_scored_avg': form_analysis.goals_scored_avg,
                'goals_conceded_avg': form_analysis.goals_conceded_avg,
                'clean_sheets_recent': form_analysis.clean_sheets_recent,
                'analysis_notes': form_analysis.analysis_notes
            })
        
        return jsonify(form_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/player/<int:player_id>/analysis')
def get_player_analysis(player_id):
    """Get analysis for a specific player"""
    try:
        gw_start = int(request.args.get('start', 1))
        gw_end = int(request.args.get('end', 10))
        gameweeks = list(range(gw_start, gw_end + 1))
        
        analysis = analyzer.analyze_player_fixtures(player_id, gameweeks)
        
        return jsonify({
            'player_id': analysis.player_id,
            'player_name': analysis.player_name,
            'position': analysis.position,
            'team_id': analysis.team_id,
            'upcoming_fixtures': [
                {
                    'gameweek': f.gameweek,
                    'opponent_name': f.opponent_name,
                    'difficulty': f.difficulty,
                    'is_home': f.is_home,
                    'recommendation': f.recommendation,
                    'analysis_notes': f.analysis_notes
                } for f in analysis.upcoming_fixtures
            ],
            'overall_recommendation': analysis.overall_recommendation,
            'key_insights': analysis.key_insights,
            'expected_points_range': analysis.expected_points_range
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Create templates and static directories if they don't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    print("🚀 Starting FPL Team Planner Web App...")
    print("📱 Open your browser and go to: http://localhost:5000")
    print("✨ Enjoy the modern web interface!")
    
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
