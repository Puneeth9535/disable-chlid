/**
 * LifeSkills Buddy - Dashboard JavaScript
 * Dashboard-specific functionality
 */

document.addEventListener('DOMContentLoaded', function() {
    initDashboard();
});

function initDashboard() {
    loadChildStats();
    initProgressCharts();
    initActivityFeed();
}

/**
 * Load child statistics
 */
async function loadChildStats() {
    const childCards = document.querySelectorAll('.child-card');
    
    for (const card of childCards) {
        const childId = card.dataset.childId;
        if (!childId) continue;
        
        try {
            const data = await window.LifeSkillsBuddy.apiRequest(`/api/child/${childId}/stats`);
            
            if (data.success) {
                updateChildCard(card, data.stats);
            }
        } catch (error) {
            console.error('Error loading child stats:', error);
        }
    }
}

/**
 * Update child card with stats
 */
function updateChildCard(card, stats) {
    const starsEl = card.querySelector('.stars-count');
    const badgesEl = card.querySelector('.badges-count');
    const levelEl = card.querySelector('.level-badge');
    
    if (starsEl) starsEl.textContent = stats.total_stars;
    if (badgesEl) badgesEl.textContent = stats.badges.length;
    if (levelEl) levelEl.textContent = `Lvl ${stats.level}`;
}

/**
 * Initialize progress charts
 */
function initProgressCharts() {
    const chartContainers = document.querySelectorAll('.chart-container');
    
    chartContainers.forEach(container => {
        const type = container.dataset.chartType;
        const data = JSON.parse(container.dataset.chartData || '{}');
        
        switch (type) {
            case 'progress':
                createProgressChart(container, data);
                break;
            case 'activity':
                createActivityChart(container, data);
                break;
            case 'emotions':
                createEmotionsChart(container, data);
                break;
        }
    });
}

/**
 * Create simple progress visualization
 */
function createProgressChart(container, data) {
    const categories = data.categories || [];
    let html = '<div class="simple-chart">';
    
    categories.forEach(cat => {
        const percentage = cat.completed / cat.total * 100 || 0;
        html += `
            <div class="chart-bar-item">
                <div class="chart-label">${cat.name}</div>
                <div class="chart-bar">
                    <div class="chart-bar-fill" style="width: ${percentage}%; background: ${cat.color}"></div>
                </div>
                <div class="chart-value">${Math.round(percentage)}%</div>
            </div>
        `;
    });
    
    html += '</div>';
    container.innerHTML = html;
}

/**
 * Initialize activity feed
 */
function initActivityFeed() {
    const activityList = document.querySelector('.activity-list');
    if (!activityList) return;
    
    // Add hover effects
    activityList.querySelectorAll('.activity-item').forEach(item => {
        item.addEventListener('mouseenter', function() {
            this.style.transform = 'translateX(5px)';
        });
        item.addEventListener('mouseleave', function() {
            this.style.transform = 'translateX(0)';
        });
    });
}

/**
 * Refresh dashboard data
 */
async function refreshDashboard() {
    window.LifeSkillsBuddy.showLoading();
    
    try {
        await loadChildStats();
        window.LifeSkillsBuddy.showToast('Dashboard updated!', 'success');
    } catch (error) {
        window.LifeSkillsBuddy.showToast('Failed to refresh data', 'error');
    } finally {
        window.LifeSkillsBuddy.hideLoading();
    }
}

// Export functions
window.DashboardModule = {
    refreshDashboard,
    loadChildStats
};