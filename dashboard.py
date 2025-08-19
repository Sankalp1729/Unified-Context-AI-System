"""
Dashboard for the Unified Context AI System
Displays daily brief and analytics
"""

import os
import sys
import json
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from flask import Flask, render_template, request, jsonify

# Add the parent directory to the path so we can import the modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core import db_connector
from core import config

app = Flask(__name__)

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/daily_brief')
def daily_brief():
    """API endpoint to get the daily brief"""
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    brief = db_connector.fetch_daily_brief(date)
    return jsonify(brief)

@app.route('/api/metrics')
def metrics():
    """API endpoint to get cognitive metrics"""
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    # Connect to the database
    conn = db_connector.sqlite3.connect(db_connector.DB_PATH)
    c = conn.cursor()
    
    # Get all cognitive metrics for the specified date
    c.execute("""
    SELECT cm.message_id, cm.summary_score, cm.intent_score, cm.response_score, cm.overall_score, m.platform
    FROM cognitive_metrics cm
    JOIN messages m ON cm.message_id = m.message_id
    WHERE m.timestamp LIKE ?
    """, (f"{date}%",))
    
    results = c.fetchall()
    conn.close()
    
    # Format the results
    metrics_data = []
    for row in results:
        metrics_data.append({
            "message_id": row[0],
            "summary_score": row[1],
            "intent_score": row[2],
            "response_score": row[3],
            "overall_score": row[4],
            "platform": row[5]
        })
    
    return jsonify(metrics_data)

@app.route('/api/platform_stats')
def platform_stats():
    """API endpoint to get message statistics by platform"""
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    # Connect to the database
    conn = db_connector.sqlite3.connect(db_connector.DB_PATH)
    c = conn.cursor()
    
    # Get message counts by platform for the specified date
    c.execute("""
    SELECT platform, COUNT(*) as count
    FROM messages
    WHERE timestamp LIKE ?
    GROUP BY platform
    """, (f"{date}%",))
    
    results = c.fetchall()
    conn.close()
    
    # Format the results
    platform_data = {}
    for row in results:
        platform_data[row[0]] = row[1]
    
    return jsonify(platform_data)

@app.route('/api/content_type_stats')
def content_type_stats():
    """API endpoint to get message statistics by content type"""
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    # Connect to the database
    conn = db_connector.sqlite3.connect(db_connector.DB_PATH)
    c = conn.cursor()
    
    # Get message counts by content type for the specified date
    c.execute("""
    SELECT content_type, COUNT(*) as count
    FROM messages
    WHERE timestamp LIKE ?
    GROUP BY content_type
    """, (f"{date}%",))
    
    results = c.fetchall()
    conn.close()
    
    # Format the results
    content_type_data = {}
    for row in results:
        content_type_data[row[0]] = row[1]
    
    return jsonify(content_type_data)

@app.route('/api/feedback_stats')
def feedback_stats():
    """API endpoint to get feedback statistics"""
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    # Connect to the database
    conn = db_connector.sqlite3.connect(db_connector.DB_PATH)
    c = conn.cursor()
    
    # Get feedback statistics for the specified date
    c.execute("""
    SELECT AVG(user_rating) as avg_rating, COUNT(*) as count
    FROM feedback
    WHERE timestamp LIKE ?
    """, (f"{date}%",))
    
    result = c.fetchone()
    conn.close()
    
    # Format the results
    feedback_data = {
        "average_rating": result[0] if result[0] is not None else 0,
        "count": result[1]
    }
    
    return jsonify(feedback_data)

@app.route('/api/submit_feedback', methods=['POST'])
def submit_feedback():
    """API endpoint to submit feedback"""
    data = request.json
    
    # Insert the feedback into the database
    feedback_id = db_connector.insert_feedback(
        feedback_id=str(db_connector.uuid.uuid4()),
        message_id=data.get('message_id'),
        user_rating=data.get('rating'),
        feedback_text=data.get('feedback_text')
    )
    
    return jsonify({"success": True, "feedback_id": feedback_id})

def generate_charts():
    """Generate charts for the dashboard"""
    # Create a directory for the charts if it doesn't exist
    os.makedirs('static/charts', exist_ok=True)
    
    # Get data for the charts
    date = datetime.now().strftime('%Y-%m-%d')
    
    # Platform distribution chart
    platform_data = json.loads(platform_stats().data)
    if platform_data:
        plt.figure(figsize=(8, 6))
        plt.bar(platform_data.keys(), platform_data.values())
        plt.title('Messages by Platform')
        plt.xlabel('Platform')
        plt.ylabel('Count')
        plt.savefig('static/charts/platform_distribution.png')
        plt.close()
    
    # Content type distribution chart
    content_type_data = json.loads(content_type_stats().data)
    if content_type_data:
        plt.figure(figsize=(8, 6))
        plt.bar(content_type_data.keys(), content_type_data.values())
        plt.title('Messages by Content Type')
        plt.xlabel('Content Type')
        plt.ylabel('Count')
        plt.savefig('static/charts/content_type_distribution.png')
        plt.close()
    
    # Cognitive metrics chart
    metrics_data = json.loads(metrics().data)
    if metrics_data:
        summary_scores = [m['summary_score'] for m in metrics_data]
        intent_scores = [m['intent_score'] for m in metrics_data]
        response_scores = [m['response_score'] for m in metrics_data]
        overall_scores = [m['overall_score'] for m in metrics_data]
        
        plt.figure(figsize=(10, 6))
        plt.boxplot([summary_scores, intent_scores, response_scores, overall_scores],
                   labels=['Summary', 'Intent', 'Response', 'Overall'])
        plt.title('Cognitive Metrics Distribution')
        plt.ylabel('Score')
        plt.savefig('static/charts/cognitive_metrics.png')
        plt.close()

def create_templates():
    """Create HTML templates for the dashboard"""
    # Create the templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    # Create the index.html template
    index_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Unified Context AI System Dashboard</title>
        <link rel="stylesheet" href="https://stackpath.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css">
        <style>
            body { padding: 20px; }
            .card { margin-bottom: 20px; }
            .chart-container { height: 300px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1 class="mb-4">Unified Context AI System Dashboard</h1>
            
            <div class="row">
                <div class="col-md-12">
                    <div class="card">
                        <div class="card-header">
                            <h5>Daily Brief</h5>
                            <div class="form-inline float-right">
                                <label for="dateSelector" class="mr-2">Date:</label>
                                <input type="date" id="dateSelector" class="form-control form-control-sm">
                            </div>
                        </div>
                        <div class="card-body">
                            <div id="dailyBrief"></div>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="row">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h5>Messages by Platform</h5>
                        </div>
                        <div class="card-body chart-container">
                            <canvas id="platformChart"></canvas>
                        </div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h5>Messages by Content Type</h5>
                        </div>
                        <div class="card-body chart-container">
                            <canvas id="contentTypeChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="row">
                <div class="col-md-12">
                    <div class="card">
                        <div class="card-header">
                            <h5>Cognitive Metrics</h5>
                        </div>
                        <div class="card-body chart-container">
                            <canvas id="metricsChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="row">
                <div class="col-md-12">
                    <div class="card">
                        <div class="card-header">
                            <h5>Feedback Summary</h5>
                        </div>
                        <div class="card-body">
                            <div id="feedbackSummary"></div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <script src="https://code.jquery.com/jquery-3.5.1.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <script>
            $(document).ready(function() {
                // Set the date selector to today
                const today = new Date().toISOString().split('T')[0];
                $('#dateSelector').val(today);
                
                // Load the initial data
                loadDailyBrief(today);
                loadPlatformStats(today);
                loadContentTypeStats(today);
                loadMetrics(today);
                loadFeedbackStats(today);
                
                // Handle date change
                $('#dateSelector').change(function() {
                    const selectedDate = $(this).val();
                    loadDailyBrief(selectedDate);
                    loadPlatformStats(selectedDate);
                    loadContentTypeStats(selectedDate);
                    loadMetrics(selectedDate);
                    loadFeedbackStats(selectedDate);
                });
                
                function loadDailyBrief(date) {
                    $.getJSON(`/api/daily_brief?date=${date}`, function(data) {
                        const briefHtml = renderDailyBrief(data);
                        $('#dailyBrief').html(briefHtml);
                    });
                }
                
                function renderDailyBrief(data) {
                    if (data.length === 0) {
                        return '<p>No messages for this date.</p>';
                    }
                    
                    let html = '<div class="table-responsive"><table class="table table-striped"><thead><tr>' +
                              '<th>Time</th><th>Platform</th><th>Content</th><th>Summary</th><th>Intent</th><th>Response</th>' +
                              '</tr></thead><tbody>';
                    
                    data.forEach(item => {
                        const message = item.message || {};
                        const summary = item.summary || {};
                        const intent = item.intent || {};
                        const response = item.response || {};
                        
                        html += `<tr>
                            <td>${new Date(message.timestamp).toLocaleTimeString()}</td>
                            <td>${message.platform}</td>
                            <td>${message.message_text.substring(0, 30)}...</td>
                            <td>${summary.summary}</td>
                            <td>${intent.intent}</td>
                            <td>${response.response_text.substring(0, 30)}...</td>
                        </tr>`;
                    });
                    
                    html += '</tbody></table></div>';
                    return html;
                }
                
                function loadPlatformStats(date) {
                    $.getJSON(`/api/platform_stats?date=${date}`, function(data) {
                        renderPlatformChart(data);
                    });
                }
                
                function renderPlatformChart(data) {
                    const ctx = document.getElementById('platformChart').getContext('2d');
                    
                    if (window.platformChart) {
                        window.platformChart.destroy();
                    }
                    
                    window.platformChart = new Chart(ctx, {
                        type: 'bar',
                        data: {
                            labels: Object.keys(data),
                            datasets: [{
                                label: 'Message Count',
                                data: Object.values(data),
                                backgroundColor: 'rgba(54, 162, 235, 0.5)',
                                borderColor: 'rgba(54, 162, 235, 1)',
                                borderWidth: 1
                            }]
                        },
                        options: {
                            scales: {
                                y: {
                                    beginAtZero: true
                                }
                            },
                            maintainAspectRatio: false
                        }
                    });
                }
                
                function loadContentTypeStats(date) {
                    $.getJSON(`/api/content_type_stats?date=${date}`, function(data) {
                        renderContentTypeChart(data);
                    });
                }
                
                function renderContentTypeChart(data) {
                    const ctx = document.getElementById('contentTypeChart').getContext('2d');
                    
                    if (window.contentTypeChart) {
                        window.contentTypeChart.destroy();
                    }
                    
                    window.contentTypeChart = new Chart(ctx, {
                        type: 'pie',
                        data: {
                            labels: Object.keys(data),
                            datasets: [{
                                data: Object.values(data),
                                backgroundColor: [
                                    'rgba(255, 99, 132, 0.5)',
                                    'rgba(54, 162, 235, 0.5)',
                                    'rgba(255, 206, 86, 0.5)',
                                    'rgba(75, 192, 192, 0.5)'
                                ],
                                borderColor: [
                                    'rgba(255, 99, 132, 1)',
                                    'rgba(54, 162, 235, 1)',
                                    'rgba(255, 206, 86, 1)',
                                    'rgba(75, 192, 192, 1)'
                                ],
                                borderWidth: 1
                            }]
                        },
                        options: {
                            maintainAspectRatio: false
                        }
                    });
                }
                
                function loadMetrics(date) {
                    $.getJSON(`/api/metrics?date=${date}`, function(data) {
                        renderMetricsChart(data);
                    });
                }
                
                function renderMetricsChart(data) {
                    if (data.length === 0) {
                        return;
                    }
                    
                    const summaryScores = data.map(item => item.summary_score);
                    const intentScores = data.map(item => item.intent_score);
                    const responseScores = data.map(item => item.response_score);
                    const overallScores = data.map(item => item.overall_score);
                    
                    const ctx = document.getElementById('metricsChart').getContext('2d');
                    
                    if (window.metricsChart) {
                        window.metricsChart.destroy();
                    }
                    
                    window.metricsChart = new Chart(ctx, {
                        type: 'radar',
                        data: {
                            labels: ['Summary', 'Intent', 'Response', 'Overall'],
                            datasets: [{
                                label: 'Average Scores',
                                data: [
                                    average(summaryScores),
                                    average(intentScores),
                                    average(responseScores),
                                    average(overallScores)
                                ],
                                backgroundColor: 'rgba(255, 99, 132, 0.2)',
                                borderColor: 'rgba(255, 99, 132, 1)',
                                borderWidth: 1
                            }]
                        },
                        options: {
                            scales: {
                                r: {
                                    beginAtZero: true,
                                    max: 1
                                }
                            },
                            maintainAspectRatio: false
                        }
                    });
                }
                
                function average(arr) {
                    return arr.reduce((a, b) => a + b, 0) / arr.length;
                }
                
                function loadFeedbackStats(date) {
                    $.getJSON(`/api/feedback_stats?date=${date}`, function(data) {
                        const html = `
                            <p><strong>Average Rating:</strong> ${data.average_rating.toFixed(2)} / 5</p>
                            <p><strong>Total Feedback:</strong> ${data.count}</p>
                        `;
                        $('#feedbackSummary').html(html);
                    });
                }
            });
        </script>
    </body>
    </html>
    """
    
    with open('templates/index.html', 'w') as f:
        f.write(index_html)

if __name__ == '__main__':
    # Create the templates
    create_templates()
    
    # Create the static directory if it doesn't exist
    os.makedirs('static', exist_ok=True)
    
    # Run the Flask app
    app.run(host=config.DASHBOARD_CONFIG['host'],
            port=config.DASHBOARD_CONFIG['port'],
            debug=config.DASHBOARD_CONFIG['debug'])
