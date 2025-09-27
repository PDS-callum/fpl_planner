// Modern FPL Team Planner JavaScript

class FPLApp {
    constructor() {
        this.currentTeam = null;
        this.players = [];
        this.teams = [];
        this.init();
    }

    async init() {
        this.setupEventListeners();
        await this.loadInitialData();
        this.showTab('team-builder');
    }

    setupEventListeners() {
        // Navigation
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const tab = e.currentTarget.dataset.tab;
                this.showTab(tab);
            });
        });

        // Filters
        document.getElementById('position-filter').addEventListener('change', () => {
            this.loadPlayers();
        });

        document.getElementById('team-filter').addEventListener('change', () => {
            this.loadPlayers();
        });

        // Drag and drop setup
        this.setupDragAndDrop();
    }

    async loadInitialData() {
        this.showLoading(true);
        
        try {
            // Load teams for filter
            const teamsResponse = await fetch('/api/teams');
            this.teams = await teamsResponse.json();
            this.populateTeamFilter();
            
            // Load players
            await this.loadPlayers();
            
        } catch (error) {
            this.showToast('Error loading data: ' + error.message, 'error');
        } finally {
            this.showLoading(false);
        }
    }

    populateTeamFilter() {
        const teamFilter = document.getElementById('team-filter');
        teamFilter.innerHTML = '<option value="ALL">All Teams</option>';
        
        this.teams.forEach(team => {
            const option = document.createElement('option');
            option.value = team.name;
            option.textContent = team.name;
            teamFilter.appendChild(option);
        });
    }

    async loadPlayers() {
        const position = document.getElementById('position-filter').value;
        const team = document.getElementById('team-filter').value;
        
        try {
            const params = new URLSearchParams();
            if (position !== 'ALL') params.append('position', position);
            if (team !== 'ALL') params.append('team', team);
            
            const response = await fetch(`/api/players?${params}`);
            this.players = await response.json();
            this.renderPlayersTable();
            
        } catch (error) {
            this.showToast('Error loading players: ' + error.message, 'error');
        }
    }

    renderPlayersTable() {
        const tbody = document.getElementById('players-tbody');
        tbody.innerHTML = '';
        
        this.players.forEach(player => {
            const row = document.createElement('tr');
            row.draggable = true;
            row.dataset.playerId = player.id;
            row.classList.add('draggable-player');
            
            row.innerHTML = `
                <td>
                    <div class="player-info">
                        <div class="player-name">${player.first_name} ${player.second_name}</div>
                        <div class="player-details">${player.web_name}</div>
                    </div>
                </td>
                <td>${player.team_name}</td>
                <td>
                    <span class="position-badge position-${player.position_name.toLowerCase()}">
                        ${player.position_name}
                    </span>
                </td>
                <td>£${player.cost_millions.toFixed(1)}m</td>
                <td>${player.total_points}</td>
                <td>${player.form || '0.0'}</td>
                <td>
                    <button class="btn btn-primary btn-sm" onclick="app.addPlayerToTeam(${player.id})">
                        <i class="fas fa-plus"></i> Add
                    </button>
                </td>
            `;
            tbody.appendChild(row);
        });
    }

    addPlayerToTeam(playerId) {
        const player = this.players.find(p => p.id === playerId);
        if (!player) return;

        if (!this.currentTeam) {
            this.currentTeam = {
                goalkeepers: [],
                defenders: [],
                midfielders: [],
                forwards: [],
                current_budget: 100.0
            };
        }

        const position = player.position_name.toLowerCase();
        const positionArray = this.currentTeam[position + 's'];
        
        // Check if position is full
        const maxPlayers = { gk: 2, def: 5, mid: 5, fwd: 3 };
        if (positionArray.length >= maxPlayers[position]) {
            this.showToast(`${position.toUpperCase()} position is full!`, 'warning');
            return;
        }

        // Check if player already in team
        const allPlayers = [
            ...this.currentTeam.goalkeepers,
            ...this.currentTeam.defenders,
            ...this.currentTeam.midfielders,
            ...this.currentTeam.forwards
        ];
        
        if (allPlayers.includes(playerId)) {
            this.showToast('Player already in team!', 'warning');
            return;
        }

        // Check budget
        const cost = player.cost_millions;
        if (this.currentTeam.current_budget - cost < 0) {
            this.showToast('Not enough budget!', 'error');
            return;
        }

        // Add player
        positionArray.push(playerId);
        this.currentTeam.current_budget -= cost;
        
        this.updateTeamDisplay();
        this.showToast(`${player.first_name} ${player.second_name} added to team!`, 'success');
    }

    removePlayerFromTeam(playerId, position) {
        if (!this.currentTeam) return;

        const positionArray = this.currentTeam[position + 's'];
        const index = positionArray.indexOf(playerId);
        
        if (index > -1) {
            const player = this.players.find(p => p.id === playerId);
            if (player) {
                this.currentTeam.current_budget += player.cost_millions;
            }
            positionArray.splice(index, 1);
            this.updateTeamDisplay();
            this.showToast('Player removed from team!', 'success');
        }
    }

    updateTeamDisplay() {
        if (!this.currentTeam) return;

        // Update budget
        document.getElementById('current-budget').textContent = this.currentTeam.current_budget.toFixed(1);

        // Update position groups
        this.updatePositionGroup('gk', this.currentTeam.goalkeepers);
        this.updatePositionGroup('def', this.currentTeam.defenders);
        this.updatePositionGroup('mid', this.currentTeam.midfielders);
        this.updatePositionGroup('fwd', this.currentTeam.forwards);
    }

    updatePositionGroup(position, playerIds) {
        const container = document.getElementById(`${position}-players`);
        container.innerHTML = '';

        playerIds.forEach(playerId => {
            const player = this.players.find(p => p.id === playerId);
            if (player) {
                const playerItem = document.createElement('div');
                playerItem.className = 'player-item';
                playerItem.dataset.playerId = playerId;
                playerItem.dataset.position = position;
                playerItem.draggable = true;
                playerItem.classList.add('draggable-team-player');
                
                playerItem.innerHTML = `
                    <div class="player-info">
                        <div class="player-name">${player.first_name} ${player.second_name}</div>
                        <div class="player-details">${player.team_name} • £${player.cost_millions.toFixed(1)}m</div>
                    </div>
                    <button class="btn btn-danger btn-sm" onclick="app.removePlayerFromTeam(${playerId}, '${position}')">
                        <i class="fas fa-times"></i>
                    </button>
                `;
                container.appendChild(playerItem);
            }
        });
    }

    showTab(tabName) {
        // Update navigation
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

        // Update content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(tabName).classList.add('active');
    }

    showLoading(show) {
        const overlay = document.getElementById('loading-overlay');
        if (show) {
            overlay.classList.add('active');
        } else {
            overlay.classList.remove('active');
        }
    }

    showToast(message, type = 'info') {
        const container = document.getElementById('toast-container');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                <i class="fas fa-${this.getToastIcon(type)}"></i>
                <span>${message}</span>
            </div>
        `;
        
        container.appendChild(toast);
        
        // Show toast
        setTimeout(() => toast.classList.add('show'), 100);
        
        // Hide toast
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => container.removeChild(toast), 300);
        }, 3000);
    }

    getToastIcon(type) {
        const icons = {
            success: 'check-circle',
            error: 'exclamation-circle',
            warning: 'exclamation-triangle',
            info: 'info-circle'
        };
        return icons[type] || 'info-circle';
    }

    setupDragAndDrop() {
        // Global drag and drop event handlers
        document.addEventListener('dragstart', (e) => {
            if (e.target.classList.contains('draggable-player') || 
                e.target.classList.contains('draggable-team-player')) {
                console.log('Drag start:', e.target.dataset.playerId);
                e.target.classList.add('dragging');
                e.dataTransfer.effectAllowed = 'move';
                e.dataTransfer.setData('text/plain', e.target.dataset.playerId);
                
                // Create custom drag image
                const dragImage = e.target.cloneNode(true);
                dragImage.style.opacity = '0.8';
                dragImage.style.transform = 'rotate(5deg)';
                document.body.appendChild(dragImage);
                e.dataTransfer.setDragImage(dragImage, 0, 0);
                setTimeout(() => document.body.removeChild(dragImage), 0);
            }
        });

        document.addEventListener('dragend', (e) => {
            if (e.target.classList.contains('draggable-player') || 
                e.target.classList.contains('draggable-team-player')) {
                e.target.classList.remove('dragging');
            }
        });

        // Make position groups droppable
        const positionGroups = ['gk', 'def', 'mid', 'fwd'];
        positionGroups.forEach(position => {
            const container = document.getElementById(`${position}-players`);
            if (container) {
                container.addEventListener('dragover', (e) => {
                    e.preventDefault();
                    e.dataTransfer.dropEffect = 'move';
                    container.classList.add('drag-over');
                    console.log('Drag over:', position);
                });

                container.addEventListener('dragleave', (e) => {
                    if (!container.contains(e.relatedTarget)) {
                        container.classList.remove('drag-over');
                    }
                });

                container.addEventListener('drop', (e) => {
                    e.preventDefault();
                    container.classList.remove('drag-over');
                    
                    const playerId = parseInt(e.dataTransfer.getData('text/plain'));
                    console.log('Drop event:', { playerId, position, target: e.target });
                    
                    // Check if this is a player from the table (new addition)
                    const draggedElement = document.querySelector(`[data-player-id="${playerId}"].dragging`);
                    
                    if (draggedElement && draggedElement.classList.contains('draggable-team-player')) {
                        // Moving player within team
                        const oldPosition = draggedElement.dataset.position;
                        this.movePlayerBetweenPositions(playerId, oldPosition, position);
                    } else {
                        // Adding new player to team
                        this.addPlayerToPosition(playerId, position);
                    }
                });
            }
        });

        // Make player table droppable for removing players
        const playersTable = document.getElementById('players-tbody');
        if (playersTable) {
            playersTable.addEventListener('dragover', (e) => {
                e.preventDefault();
                e.dataTransfer.dropEffect = 'move';
            });

            playersTable.addEventListener('drop', (e) => {
                e.preventDefault();
                const playerId = parseInt(e.dataTransfer.getData('text/plain'));
                const draggedElement = e.target.closest('.draggable-team-player');
                
                if (draggedElement) {
                    const position = draggedElement.dataset.position;
                    this.removePlayerFromTeam(playerId, position);
                }
            });
        }
    }

    addPlayerToPosition(playerId, position) {
        console.log('addPlayerToPosition called:', { playerId, position });
        
        const player = this.players.find(p => p.id === playerId);
        if (!player) {
            console.log('Player not found:', playerId);
            return;
        }

        if (!this.currentTeam) {
            this.currentTeam = {
                goalkeepers: [],
                defenders: [],
                midfielders: [],
                forwards: [],
                current_budget: 100.0
            };
        }

        const positionArray = this.currentTeam[position + 's'];
        
        // Check if position is full
        const maxPlayers = { gk: 2, def: 5, mid: 5, fwd: 3 };
        if (positionArray.length >= maxPlayers[position]) {
            this.showToast(`${position.toUpperCase()} position is full!`, 'warning');
            return;
        }

        // Check if player already in team
        const allPlayers = [
            ...this.currentTeam.goalkeepers,
            ...this.currentTeam.defenders,
            ...this.currentTeam.midfielders,
            ...this.currentTeam.forwards
        ];
        
        if (allPlayers.includes(playerId)) {
            this.showToast('Player already in team!', 'warning');
            return;
        }

        // Check budget
        const cost = player.cost_millions;
        if (this.currentTeam.current_budget - cost < 0) {
            this.showToast('Not enough budget!', 'error');
            return;
        }

        // Add player
        positionArray.push(playerId);
        this.currentTeam.current_budget -= cost;
        
        console.log('Player added successfully:', { player: player.first_name, position, newBudget: this.currentTeam.current_budget });
        
        this.updateTeamDisplay();
        this.showToast(`${player.first_name} ${player.second_name} added to ${position.toUpperCase()}!`, 'success');
    }

    movePlayerBetweenPositions(playerId, fromPosition, toPosition) {
        if (!this.currentTeam) return;

        const fromArray = this.currentTeam[fromPosition + 's'];
        const toArray = this.currentTeam[toPosition + 's'];
        
        // Check if target position is full
        const maxPlayers = { gk: 2, def: 5, mid: 5, fwd: 3 };
        if (toArray.length >= maxPlayers[toPosition]) {
            this.showToast(`${toPosition.toUpperCase()} position is full!`, 'warning');
            return;
        }

        // Remove from old position
        const index = fromArray.indexOf(playerId);
        if (index > -1) {
            fromArray.splice(index, 1);
        }

        // Add to new position
        toArray.push(playerId);
        
        this.updateTeamDisplay();
        this.showToast(`Player moved to ${toPosition.toUpperCase()}!`, 'success');
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new FPLApp();
});

// Add some CSS for position badges
const style = document.createElement('style');
style.textContent = `
    .position-badge {
        display: inline-block;
        padding: 0.25rem 0.5rem;
        border-radius: 0.375rem;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
    }
    
    .position-gk {
        background: #fef3c7;
        color: #92400e;
    }
    
    .position-def {
        background: #dbeafe;
        color: #1e40af;
    }
    
    .position-mid {
        background: #dcfce7;
        color: #166534;
    }
    
    .position-fwd {
        background: #fecaca;
        color: #991b1b;
    }
`;
document.head.appendChild(style);
