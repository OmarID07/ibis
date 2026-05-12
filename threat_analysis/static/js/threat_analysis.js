// Threat Analysis Dashboard JavaScript

// API Configuration
const API_BASE = '/threat-analysis/api';

// Initialize threat data on page load
async function loadThreatData() {
    try {
        // Load all threat data in parallel
        Promise.all([
            loadAnomalies(),
            loadBehavioralPatterns(),
            loadThreatReports()
        ]).then(() => {
            console.log('Threat analysis dashboard loaded successfully');
        }).catch(error => {
            console.error('Error loading threat data:', error);
        });
    } catch (error) {
        console.error('Error initializing threat data:', error);
    }
}

// Load Anomalies
async function loadAnomalies() {
    try {
        const response = await fetch(`${API_BASE}/anomalies/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            }
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        
        const data = await response.json();
        displayAnomalies(data.anomalies || []);
        document.getElementById('anomalyCount').textContent = data.anomalies_detected || 0;
        
    } catch (error) {
        console.error('Error loading anomalies:', error);
        document.getElementById('anomalyList').innerHTML = `
            <div class="alert alert-danger">
                <i class="fas fa-exclamation-triangle"></i> Error loading anomalies
            </div>
        `;
    }
}

// Load Behavioral Patterns
async function loadBehavioralPatterns() {
    try {
        const response = await fetch(`${API_BASE}/behavior/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            },
            body: JSON.stringify({ time_window_days: 30 })
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        
        const data = await response.json();
        displayPatterns(data.patterns || []);
        document.getElementById('patternCount').textContent = data.patterns_detected || 0;
        
    } catch (error) {
        console.error('Error loading behavioral patterns:', error);
        document.getElementById('patternList').innerHTML = `
            <div class="alert alert-danger">
                <i class="fas fa-exclamation-triangle"></i> Error loading patterns
            </div>
        `;
    }
}

// Load Threat Reports
async function loadThreatReports() {
    try {
        // This would typically load from a list endpoint
        // For now, we'll show a placeholder
        const tbody = document.getElementById('threatReportsBody');
        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="text-center text-secondary py-4">
                    No threat reports available. Select an entity to generate a report.
                </td>
            </tr>
        `;
        
    } catch (error) {
        console.error('Error loading threat reports:', error);
    }
}

// Display Anomalies
function displayAnomalies(anomalies) {
    const container = document.getElementById('anomalyList');
    
    if (!anomalies || anomalies.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">
                    <i class="fas fa-check-circle" style="color: #00ff9f;"></i>
                </div>
                <div class="empty-state-text">No anomalies detected</div>
                <small class="text-secondary">System operating normally</small>
            </div>
        `;
        return;
    }
    
    let html = '';
    anomalies.forEach((anomaly, index) => {
        const severity = anomaly.severity || 'medium';
        const severityClass = getSeverityClass(severity);
        
        html += `
            <div class="threat-item">
                <div class="threat-item-header">
                    <div class="threat-item-title">
                        <span class="status-indicator ${severityClass}"></span>
                        ${anomaly.entity_name || 'Unknown Entity'}
                    </div>
                    <span class="anomaly-badge">${severity.toUpperCase()}</span>
                </div>
                <div class="threat-item-description">
                    ${anomaly.description || 'Anomalous behavior detected'}
                </div>
                <div class="threat-item-details">
                    <div class="threat-item-detail">
                        <i class="fas fa-calendar"></i>
                        ${formatDate(anomaly.timestamp)}
                    </div>
                    <div class="threat-item-detail">
                        <i class="fas fa-chart-bar"></i>
                        Confidence: ${(anomaly.confidence * 100).toFixed(1)}%
                    </div>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

// Display Behavioral Patterns
function displayPatterns(patterns) {
    const container = document.getElementById('patternList');
    
    if (!patterns || patterns.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">
                    <i class="fas fa-chart-line" style="color: #00d4ff;"></i>
                </div>
                <div class="empty-state-text">No patterns identified</div>
                <small class="text-secondary">Insufficient historical data</small>
            </div>
        `;
        return;
    }
    
    let html = '';
    patterns.forEach((pattern, index) => {
        const type = pattern.pattern_type || 'unknown';
        
        html += `
            <div class="threat-item">
                <div class="threat-item-header">
                    <div class="threat-item-title">
                        <span class="status-indicator medium"></span>
                        ${pattern.entity_name || 'Unknown Entity'}
                    </div>
                    <span class="pattern-badge">${type.toUpperCase()}</span>
                </div>
                <div class="threat-item-description">
                    ${pattern.description || 'Behavioral pattern identified'}
                </div>
                <div class="threat-item-details">
                    <div class="threat-item-detail">
                        <i class="fas fa-clock"></i>
                        Window: ${pattern.time_window || 30} days
                    </div>
                    <div class="threat-item-detail">
                        <i class="fas fa-exclamation"></i>
                        Deviation: ${(pattern.deviation || 0).toFixed(2)}%
                    </div>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

// Run Anomaly Detection
async function runAnomalyDetection() {
    const btn = event.target.closest('button');
    const originalText = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';
    btn.disabled = true;
    
    try {
        await loadAnomalies();
        showNotification('Anomaly detection completed', 'success');
    } catch (error) {
        showNotification('Error running anomaly detection', 'error');
        console.error(error);
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

// Run Behavior Analysis
async function runBehaviorAnalysis() {
    const btn = event.target.closest('button');
    const originalText = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';
    btn.disabled = true;
    
    try {
        await loadBehavioralPatterns();
        showNotification('Behavioral analysis completed', 'success');
    } catch (error) {
        showNotification('Error running behavioral analysis', 'error');
        console.error(error);
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

// Refresh all threat data
async function refreshThreatData() {
    const btn = event.target.closest('button');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Refreshing...';
    
    try {
        await loadThreatData();
        showNotification('Threat data refreshed', 'success');
    } catch (error) {
        showNotification('Error refreshing threat data', 'error');
        console.error(error);
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fa fa-sync-alt"></i> Refresh';
    }
}

// Get Threat Report for Entity
async function getThreatReport(entityId) {
    try {
        const response = await fetch(`${API_BASE}/threat-report/${entityId}/`, {
            headers: {
                'X-CSRFToken': getCSRFToken()
            }
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        
        const data = await response.json();
        displayThreatReport(data.report);
        
    } catch (error) {
        console.error('Error fetching threat report:', error);
        showNotification('Error loading threat report', 'error');
    }
}

// Get Entity Threat Score
async function getEntityThreatScore(entityId) {
    try {
        const response = await fetch(`${API_BASE}/threat-score/${entityId}/`, {
            headers: {
                'X-CSRFToken': getCSRFToken()
            }
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        
        const data = await response.json();
        return {
            threatLevel: data.threat_level,
            threatScore: data.threat_score
        };
        
    } catch (error) {
        console.error('Error fetching threat score:', error);
        return null;
    }
}

// Display Threat Report
function displayThreatReport(report) {
    if (!report) return;
    
    const tbody = document.getElementById('threatReportsBody');
    let html = '';
    
    // If report is an array of reports
    if (Array.isArray(report)) {
        report.forEach(r => {
            html += generateReportRow(r);
        });
    } else {
        html = generateReportRow(report);
    }
    
    tbody.innerHTML = html;
}

// Generate Report Row HTML
function generateReportRow(report) {
    const threatLevel = report.threat_level || 'unknown';
    const threatScore = (report.threat_score || 0).toFixed(2);
    const threatLevelClass = getThreatLevelClass(threatLevel);
    
    return `
        <tr class="threat-level-${threatLevelClass}">
            <td>${report.entity_name || 'Unknown'}</td>
            <td>
                <span class="threat-badge threat-level-${threatLevelClass}">
                    ${threatLevel.toUpperCase()}
                </span>
            </td>
            <td>
                <span class="threat-score" style="font-size: 20px;">${threatScore}</span>
            </td>
            <td>${formatDate(report.last_updated) || 'N/A'}</td>
            <td>
                <button class="btn btn-sm btn-info" onclick="viewReportDetails('${report.entity_id}')">
                    <i class="fas fa-eye"></i> View
                </button>
            </td>
        </tr>
    `;
}

// View Report Details
function viewReportDetails(entityId) {
    // This could open a modal or navigate to detailed report
    getThreatReport(entityId);
}

// Helper Functions

// Get CSRF Token
function getCSRFToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]')?.value || 
           document.cookie.split('; ').find(row => row.startsWith('csrftoken='))?.split('=')[1] || 
           '';
}

// Get Severity Class
function getSeverityClass(severity) {
    const severityMap = {
        'critical': 'critical',
        'high': 'high',
        'medium': 'medium',
        'low': 'low'
    };
    return severityMap[severity?.toLowerCase()] || 'medium';
}

// Get Threat Level Class
function getThreatLevelClass(level) {
    const levelMap = {
        'critical': 'critical',
        'high': 'high',
        'medium': 'medium',
        'low': 'low'
    };
    return levelMap[level?.toLowerCase()] || 'medium';
}

// Format Date
function formatDate(dateString) {
    if (!dateString) return 'N/A';
    
    const date = new Date(dateString);
    const now = new Date();
    const diff = now - date;
    
    // If less than 1 hour, show "X minutes ago"
    if (diff < 3600000) {
        const minutes = Math.floor(diff / 60000);
        return `${minutes}m ago`;
    }
    
    // If less than 1 day, show "X hours ago"
    if (diff < 86400000) {
        const hours = Math.floor(diff / 3600000);
        return `${hours}h ago`;
    }
    
    // Otherwise, show full date
    return date.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: date.getFullYear() !== now.getFullYear() ? 'numeric' : undefined
    });
}

// Show Notification
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} position-fixed top-0 end-0 m-3`;
    notification.style.zIndex = '9999';
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        ${message}
    `;
    
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        notification.remove();
    }, 5000);
}

// Real-time data update (optional - poll every 5 minutes)
function startAutoRefresh(interval = 300000) {
    setInterval(loadThreatData, interval);
}

// Export for use in other modules
window.ThreatAnalysis = {
    loadThreatData,
    loadAnomalies,
    loadBehavioralPatterns,
    runAnomalyDetection,
    runBehaviorAnalysis,
    refreshThreatData,
    getThreatReport,
    getEntityThreatScore,
    startAutoRefresh
};
