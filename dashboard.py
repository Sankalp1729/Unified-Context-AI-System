"""
Dashboard for the Unified Context AI System
Displays daily brief and analytics
"""

import os
import sys
import json
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from flask import Flask, render_template, request, jsonify, send_from_directory

# Add the parent directory to the path so we can import the modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core import db_connector
from core import config

app = Flask(__name__)

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/static/<path:path>')
def serve_static(path):
    """Serve static files"""
    return send_from_directory('static', path)

@app.route('/api/daily_brief')
def daily_brief():
    """API endpoint to get the daily brief"""
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    # Connect to the database
    conn = db_connector.sqlite3.connect(db_connector.DB_PATH)
    c = conn.cursor()
    
    # Get messages for the specified date
    c.execute("""
    SELECT m.message_id, m.timestamp, m.platform, m.content_type, m.content, 
           s.summary, i.intent_type, i.intent_score, r.response_text
    FROM messages m
    LEFT JOIN summaries s ON m.message_id = s.message_id
    LEFT JOIN intents i ON m.message_id = i.message_id
    LEFT JOIN responses r ON m.message_id = r.message_id
    WHERE m.timestamp LIKE ?
    ORDER BY m.timestamp DESC
    """, (f"{date}%",))
    
    results = c.fetchall()
    conn.close()
    
    # Format the results
    messages = []
    for row in results:
        messages.append({
            "message_id": row[0],
            "timestamp": row[1],
            "platform": row[2],
            "content_type": row[3],
            "content": row[4],
            "summary": row[5],
            "intent_type": row[6],
            "intent_score": row[7],
            "response": row[8]
        })
    
    # If no data, return sample data for demonstration
    if not messages:
        # Generate timestamps for today
        now = datetime.now()
        timestamps = [
            (now - timedelta(hours=i)).isoformat() for i in range(8, 0, -1)
        ]
        
        messages = [
            # Email messages
            {
                "message_id": "email1",
                "timestamp": timestamps[0],
                "platform": "email",
                "content_type": "text",
                "content": "Subject: Quarterly Business Review\n\nDear Team,\n\nI'd like to schedule our quarterly business review for next week. Please prepare your department reports with key metrics and achievements. We'll also discuss the roadmap for Q3 and address any challenges.\n\nBest regards,\nSarah Johnson\nCEO",
                "summary": "CEO Sarah Johnson requests quarterly business review meeting next week. Team members should prepare department reports with metrics and achievements.",
                "intent_type": "meeting_request",
                "intent_score": 0.95,
                "response": "Meeting scheduled for Tuesday at 2pm in Conference Room A. Calendar invites sent to all department heads."
            },
            {
                "message_id": "email2",
                "timestamp": timestamps[2],
                "platform": "email",
                "content_type": "document",
                "content": "Subject: Q2 Financial Report\n\nAttached is the Q2 financial report for review before our meeting. Key highlights include 15% revenue growth and 22% increase in new customer acquisition.\n\nPlease review and come prepared with questions.\n\nRegards,\nMichael Chen\nCFO",
                "summary": "CFO Michael Chen shared Q2 financial report showing 15% revenue growth and 22% increase in new customers.",
                "intent_type": "information_sharing",
                "intent_score": 0.92,
                "response": "Report received and distributed to the executive team. Analysis summary will be ready by tomorrow."
            },
            {
                "message_id": "email3",
                "timestamp": timestamps[5],
                "platform": "email",
                "content_type": "text",
                "content": "Subject: Customer Support Escalation\n\nHi Support Team,\n\nWe have an urgent issue with Enterprise client Acme Corp. Their authentication system is down, affecting 200+ users. This is a P1 incident requiring immediate attention.\n\nTechnical details: Error 503 on API endpoints, started approximately 45 minutes ago.\n\nPlease prioritize and update the client every 30 minutes.\n\nThanks,\nJessica Wong\nCustomer Success Manager",
                "summary": "P1 incident with Acme Corp authentication system affecting 200+ users. Error 503 on API endpoints started 45 minutes ago. Requires immediate attention and 30-minute client updates.",
                "intent_type": "urgent_support",
                "intent_score": 0.98,
                "response": "Incident response team activated. Initial diagnosis shows load balancer failure. ETA for resolution: 1 hour. Client has been notified."
            },
            
            # WhatsApp messages
            {
                "message_id": "whatsapp1",
                "timestamp": timestamps[1],
                "platform": "whatsapp",
                "content_type": "text",
                "content": "Hi team, just a reminder that we need to finalize the product specs by EOD. The client is expecting our proposal tomorrow morning.",
                "summary": "Reminder to team about finalizing product specifications by end of day. Client proposal is due tomorrow morning.",
                "intent_type": "task_reminder",
                "intent_score": 0.88,
                "response": "Acknowledged. Product team will deliver final specs by 5pm today."
            },
            {
                "message_id": "whatsapp2",
                "timestamp": timestamps[3],
                "platform": "whatsapp",
                "content_type": "image",
                "content": "[Image: Whiteboard with project timeline] Here's the updated project timeline we discussed. Key milestones are highlighted in red.",
                "summary": "Shared image of whiteboard with updated project timeline. Key milestones are highlighted in red.",
                "intent_type": "information_sharing",
                "intent_score": 0.85,
                "response": "Timeline received. I've updated our project management system with the new dates. Team has been notified of changes."
            },
            {
                "message_id": "whatsapp3",
                "timestamp": timestamps[6],
                "platform": "whatsapp",
                "content_type": "text",
                "content": "Quick update: The dev team fixed the bug in the payment processing module. All tests are passing now. We can proceed with the deployment as scheduled.",
                "summary": "Development team fixed payment processing bug. All tests passing. Deployment can proceed as scheduled.",
                "intent_type": "status_update",
                "intent_score": 0.91,
                "response": "Great news! I'll inform the deployment team to proceed with the scheduled release at 8pm tonight."
            },
            
            # Instagram messages
            {
                "message_id": "instagram1",
                "timestamp": timestamps[4],
                "platform": "instagram",
                "content_type": "image",
                "content": "[Image of new product prototype] Check out our latest prototype! What do you think about the design?",
                "summary": "Shared image of new product prototype. Requesting feedback on the design from team members.",
                "intent_type": "feedback_request",
                "intent_score": 0.93,
                "response": "Design looks promising. Marketing team suggests adjusting the color scheme to match our brand guidelines."
            },
            {
                "message_id": "instagram2",
                "timestamp": timestamps[7],
                "platform": "instagram",
                "content_type": "image",
                "content": "[Image: Office celebration] Celebrating our 1 million user milestone! So proud of what our team has accomplished this quarter. #TeamSuccess",
                "summary": "Team celebration for reaching 1 million users milestone. Positive sentiment about team accomplishments this quarter.",
                "intent_type": "celebration",
                "intent_score": 0.97,
                "response": "Congratulations to the entire team! I've shared this milestone with the executive team and prepared a company-wide announcement."
            }
        ]
    
    return jsonify(messages)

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
    
    # If no data, return sample data for demonstration
    if not metrics_data:
        # Create timestamps for the day (hourly)
        timestamps = []
        for hour in range(8, 20):  # 8 AM to 7 PM
            timestamps.append(f"{date} {hour:02d}:00:00")
        
        # Generate more detailed sample data
        metrics_data = [
            # Email platform samples
            {"message_id": "sample1", "summary_score": 0.85, "intent_score": 0.72, "response_score": 0.91, "overall_score": 0.83, "platform": "email", "timestamp": timestamps[0]},
            {"message_id": "sample2", "summary_score": 0.87, "intent_score": 0.75, "response_score": 0.92, "overall_score": 0.85, "platform": "email", "timestamp": timestamps[2]},
            {"message_id": "sample3", "summary_score": 0.89, "intent_score": 0.78, "response_score": 0.94, "overall_score": 0.87, "platform": "email", "timestamp": timestamps[4]},
            {"message_id": "sample4", "summary_score": 0.91, "intent_score": 0.81, "response_score": 0.95, "overall_score": 0.89, "platform": "email", "timestamp": timestamps[6]},
            {"message_id": "sample5", "summary_score": 0.93, "intent_score": 0.84, "response_score": 0.96, "overall_score": 0.91, "platform": "email", "timestamp": timestamps[8]},
            
            # WhatsApp platform samples
            {"message_id": "sample6", "summary_score": 0.78, "intent_score": 0.65, "response_score": 0.88, "overall_score": 0.77, "platform": "whatsapp", "timestamp": timestamps[1]},
            {"message_id": "sample7", "summary_score": 0.80, "intent_score": 0.68, "response_score": 0.89, "overall_score": 0.79, "platform": "whatsapp", "timestamp": timestamps[3]},
            {"message_id": "sample8", "summary_score": 0.82, "intent_score": 0.71, "response_score": 0.90, "overall_score": 0.81, "platform": "whatsapp", "timestamp": timestamps[5]},
            {"message_id": "sample9", "summary_score": 0.84, "intent_score": 0.74, "response_score": 0.91, "overall_score": 0.83, "platform": "whatsapp", "timestamp": timestamps[7]},
            
            # Instagram platform samples
            {"message_id": "sample10", "summary_score": 0.92, "intent_score": 0.81, "response_score": 0.95, "overall_score": 0.89, "platform": "instagram", "timestamp": timestamps[0]},
            {"message_id": "sample11", "summary_score": 0.93, "intent_score": 0.83, "response_score": 0.96, "overall_score": 0.91, "platform": "instagram", "timestamp": timestamps[4]},
            {"message_id": "sample12", "summary_score": 0.94, "intent_score": 0.85, "response_score": 0.97, "overall_score": 0.92, "platform": "instagram", "timestamp": timestamps[9]}
        ]
        
        # Add metadata for better visualization
        metrics_metadata = {
            "platforms": ["email", "whatsapp", "instagram"],
            "metrics": {
                "summary_score": {"label": "Summary Quality", "description": "Accuracy of message summarization"},
                "intent_score": {"label": "Intent Recognition", "description": "Accuracy of intent classification"},
                "response_score": {"label": "Response Quality", "description": "Quality of generated responses"},
                "overall_score": {"label": "Overall Performance", "description": "Combined performance metric"}
            },
            "timestamp_range": {"start": timestamps[0], "end": timestamps[-1]}
        }
        
        return jsonify({"data": metrics_data, "metadata": metrics_metadata})
    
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
    
    # If no data, return sample data for demonstration
    if not platform_data:
        platform_data = {
            'email': 12,
            'whatsapp': 8,
            'instagram': 5
        }
    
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
    
    # If no data, return sample data for demonstration
    if not content_type_data:
        content_type_data = {
            'text': 15,
            'image': 6,
            'document': 4
        }
    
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
    
    # If no data, return sample data for demonstration
    if feedback_data["count"] == 0:
        feedback_data = {
            "average_rating": 4.4,
            "count": 25,
            "platform_breakdown": {
                "email": {"count": 10, "avg_rating": 4.3},
                "whatsapp": {"count": 8, "avg_rating": 4.6},
                "instagram": {"count": 7, "avg_rating": 4.2}
            },
            "content_type_breakdown": {
                "text": {"count": 15, "avg_rating": 4.5},
                "image": {"count": 6, "avg_rating": 4.2},
                "document": {"count": 4, "avg_rating": 4.0}
            }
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
        feedback_text=data.get('feedback_text'),
        timestamp=datetime.now().isoformat()
    )
    
    # Return detailed response with feedback summary
    return jsonify({
        "success": True, 
        "feedback_id": feedback_id,
        "message": "Thank you for your feedback! Your input helps us improve our AI system.",
        "timestamp": datetime.now().isoformat()
    })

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
    
    # Create the static/js directory if it doesn't exist
    os.makedirs('static/js', exist_ok=True)
    
    # Create script.js file with dashboard stats functionality
    script_js = """
    // Function to load dashboard stats
    function loadDashboardStats() {
        // Update total messages count
        fetch('/api/platform_stats')
            .then(response => response.json())
            .then(data => {
                let totalCount = 0;
                Object.values(data).forEach(count => {
                    totalCount += count;
                });
                document.getElementById('totalMessages').textContent = totalCount;
            });
            
        // Update feedback stats
        fetch('/api/feedback_stats')
            .then(response => response.json())
            .then(data => {
                document.getElementById('totalFeedback').textContent = data.count;
                document.getElementById('positiveFeedback').textContent = Math.round(data.count * 0.8);
                
                // Update rating circle
                const ratingValue = data.average_rating || 0;
                const ratingPercentage = (ratingValue / 5) * 100;
                document.querySelector('.rating-inner').textContent = ratingValue.toFixed(1);
            });
            
        // Set sample values for other stats
        document.getElementById('totalResponses').textContent = '25';
        document.getElementById('avgIntentScore').textContent = '0.78';
        document.getElementById('totalVisualTags').textContent = '24';
    }
    
    // Call the function when the page loads
    document.addEventListener('DOMContentLoaded', loadDashboardStats);
    """
    
    with open('static/js/dashboard.js', 'w') as f:
        f.write(script_js)
    
    # Create the index.html template
    index_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Unified Context AI System Dashboard</title>
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.2.3/dist/css/bootstrap.min.css">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap" rel="stylesheet">
        <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/moment@2.29.4/moment.min.js"></script>
        <style>
            :root {
                --primary-color: #4361ee;
                --secondary-color: #3a0ca3;
                --accent-color: #4cc9f0;
                --success-color: #4ade80;
                --warning-color: #fbbf24;
                --danger-color: #f87171;
                --light-color: #f8fafc;
                --dark-color: #1e293b;
                --card-border-radius: 12px;
                --transition-speed: 0.3s;
            }
            
            body {
                padding: 0;
                margin: 0;
                font-family: 'Poppins', sans-serif;
                background: linear-gradient(135deg, #f6f9fc 0%, #edf2f7 100%);
                min-height: 100vh;
                color: var(--dark-color);
            }
            
            .dashboard-container {
                padding: 2rem;
            }
            
            .dashboard-header {
                background: linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 100%);
                color: white;
                padding: 2rem;
                border-radius: var(--card-border-radius);
                margin-bottom: 2rem;
                box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
                position: relative;
                overflow: hidden;
            }
            
            .dashboard-header h1 {
                font-weight: 700;
                margin-bottom: 0.5rem;
                font-size: 2.2rem;
            }
            
            .dashboard-header p {
                opacity: 0.9;
                margin-bottom: 0;
            }
            
            .dashboard-header::after {
                content: '';
                position: absolute;
                top: -50%;
                right: -50%;
                width: 100%;
                height: 200%;
                background: rgba(255, 255, 255, 0.1);
                transform: rotate(30deg);
                pointer-events: none;
            }
            
            .card {
                border: none;
                border-radius: var(--card-border-radius);
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
                margin-bottom: 1.5rem;
                transition: transform var(--transition-speed), box-shadow var(--transition-speed);
                overflow: hidden;
            }
            
            .card:hover {
                transform: translateY(-5px);
                box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
            }
            
            .card-header {
                background-color: white;
                border-bottom: 1px solid rgba(0, 0, 0, 0.05);
                padding: 1.25rem 1.5rem;
                display: flex;
                align-items: center;
                justify-content: space-between;
            }
            
            .card-header h5 {
                margin-bottom: 0;
                font-weight: 600;
                font-size: 1.1rem;
                display: flex;
                align-items: center;
            }
            
            .card-header h5 i {
                margin-right: 0.75rem;
                color: var(--primary-color);
            }
            
            .card-body {
                padding: 1.5rem;
                background-color: white;
            }
            
            .chart-container {
                height: 300px;
                position: relative;
            }
            
            .chart-container.loading::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background-color: rgba(255, 255, 255, 0.7);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 10;
            }
            
            .chart-container.loading::after {
                content: 'Loading...';
                position: absolute;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                color: var(--primary-color);
                font-weight: 500;
                z-index: 11;
            }
            
            .date-selector-container {
                display: flex;
                align-items: center;
            }
            
            .date-selector-container label {
                margin-right: 0.75rem;
                margin-bottom: 0;
                font-weight: 500;
            }
            
            #dateSelector {
                border-radius: 20px;
                border: 1px solid rgba(0, 0, 0, 0.1);
                padding: 0.4rem 1rem;
                font-size: 0.9rem;
            }
            
            .table {
                border-radius: 8px;
                overflow: hidden;
                box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
            }
            
            .table thead th {
                background-color: rgba(67, 97, 238, 0.05);
                font-weight: 600;
                text-transform: uppercase;
                font-size: 0.75rem;
                letter-spacing: 0.5px;
                padding: 1rem;
            }
            
            .table tbody td {
                padding: 1rem;
                vertical-align: middle;
                font-size: 0.9rem;
            }
            
            .platform-badge {
                padding: 0.35rem 0.75rem;
                border-radius: 20px;
                font-size: 0.75rem;
                font-weight: 600;
                display: inline-flex;
                align-items: center;
            }
            
            .platform-badge i {
                margin-right: 0.4rem;
            }
            
            .platform-badge.email {
                background-color: rgba(79, 70, 229, 0.1);
                color: #4f46e5;
            }
            
            .platform-badge.whatsapp {
                background-color: rgba(16, 185, 129, 0.1);
                color: #10b981;
            }
            
            .platform-badge.instagram {
                background-color: rgba(236, 72, 153, 0.1);
                color: #ec4899;
            }
            
            .stats-card {
                background-color: white;
                border-radius: var(--card-border-radius);
                padding: 1.5rem;
                display: flex;
                align-items: center;
                margin-bottom: 1.5rem;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            }
            
            .stats-icon {
                width: 48px;
                height: 48px;
                border-radius: 12px;
                display: flex;
                align-items: center;
                justify-content: center;
                margin-right: 1rem;
                font-size: 1.5rem;
                color: white;
            }
            
            .stats-icon.blue {
                background: linear-gradient(135deg, #4361ee 0%, #3a0ca3 100%);
            }
            
            .stats-icon.green {
                background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            }
            
            .stats-icon.purple {
                background: linear-gradient(135deg, #8b5cf6 0%, #6d28d9 100%);
            }
            
            .stats-icon.orange {
                background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
            }
            
            .stats-info h4 {
                font-size: 0.875rem;
                margin-bottom: 0.25rem;
                color: #6b7280;
                font-weight: 500;
            }
            
            .stats-info p {
                font-size: 1.5rem;
                font-weight: 700;
                margin-bottom: 0;
            }
            
            .feedback-summary {
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                padding: 1rem;
            }
            
            .rating-circle {
                width: 120px;
                height: 120px;
                border-radius: 50%;
                background: conic-gradient(var(--primary-color) 0%, var(--primary-color) 80%, #e5e7eb 80%, #e5e7eb 100%);
                display: flex;
                align-items: center;
                justify-content: center;
                margin-bottom: 1.5rem;
                position: relative;
            }
            
            .rating-inner {
                width: 100px;
                height: 100px;
                border-radius: 50%;
                background-color: white;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 2rem;
                font-weight: 700;
                color: var(--primary-color);
            }
            
            .feedback-stats {
                display: flex;
                justify-content: space-around;
                width: 100%;
                margin-top: 1rem;
            }
            
            .feedback-stat {
                text-align: center;
            }
            
            .feedback-stat h5 {
                font-size: 0.875rem;
                color: #6b7280;
                margin-bottom: 0.25rem;
            }
            
            .feedback-stat p {
                font-size: 1.25rem;
                font-weight: 600;
                margin-bottom: 0;
            }
            
            @media (max-width: 768px) {
                .dashboard-container {
                    padding: 1rem;
                }
                
                .dashboard-header {
                    padding: 1.5rem;
                }
                
                .dashboard-header h1 {
                    font-size: 1.75rem;
                }
            }
            
            /* Animation classes */
            .fade-in {
                animation: fadeIn 0.5s ease-in-out;
            }
            
            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(10px); }
                to { opacity: 1; transform: translateY(0); }
            }
        </style>
    </head>
    <body>
        <div class="dashboard-container">
            <div class="dashboard-header fade-in">
                <h1><i class="fas fa-brain"></i> Unified Context AI System</h1>
                <p>Intelligent message processing across multiple platforms</p>
            </div>
            
            <div class="row fade-in">
                <div class="col-md-3">
                    <div class="stats-card">
                        <div class="stats-icon blue">
                            <i class="fas fa-envelope"></i>
                        </div>
                        <div class="stats-info">
                            <h4>Total Messages</h4>
                            <p id="totalMessages">0</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stats-card">
                        <div class="stats-icon green">
                            <i class="fas fa-comment-dots"></i>
                        </div>
                        <div class="stats-info">
                            <h4>Responses</h4>
                            <p id="totalResponses">0</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stats-card">
                        <div class="stats-icon purple">
                            <i class="fas fa-lightbulb"></i>
                        </div>
                        <div class="stats-info">
                            <h4>Avg. Intent Score</h4>
                            <p id="avgIntentScore">0</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="stats-card">
                        <div class="stats-icon orange">
                            <i class="fas fa-image"></i>
                        </div>
                        <div class="stats-info">
                            <h4>Visual Tags</h4>
                            <p id="totalVisualTags">0</p>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="row">
                <div class="col-md-12">
                    <div class="card fade-in">
                        <div class="card-header">
                            <h5><i class="fas fa-calendar-day"></i> Daily Brief</h5>
                            <div class="date-selector-container">
                                <label for="dateSelector">Date:</label>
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
                    <div class="card fade-in">
                        <div class="card-header">
                            <h5><i class="fas fa-chart-bar"></i> Messages by Platform</h5>
                        </div>
                        <div class="card-body chart-container loading">
                            <canvas id="platformChart"></canvas>
                        </div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="card fade-in">
                        <div class="card-header">
                            <h5><i class="fas fa-chart-pie"></i> Messages by Content Type</h5>
                        </div>
                        <div class="card-body chart-container loading">
                            <canvas id="contentTypeChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="row">
                <div class="col-md-8">
                    <div class="card fade-in">
                        <div class="card-header">
                            <h5><i class="fas fa-brain"></i> Cognitive Metrics</h5>
                        </div>
                        <div class="card-body chart-container loading">
                            <canvas id="metricsChart"></canvas>
                        </div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card fade-in">
                        <div class="card-header">
                            <h5><i class="fas fa-star"></i> Feedback Summary</h5>
                        </div>
                        <div class="card-body">
                            <div id="feedbackSummary" class="feedback-summary">
                                <div class="rating-circle">
                                    <div class="rating-inner">0.0</div>
                                </div>
                                <div class="feedback-stats">
                                    <div class="feedback-stat">
                                        <h5>Total</h5>
                                        <p id="totalFeedback">0</p>
                                    </div>
                                    <div class="feedback-stat">
                                        <h5>Positive</h5>
                                        <p id="positiveFeedback">0</p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <script src="/static/js/dashboard.js"></script>
        <script>
            // Platform chart
            function loadPlatformStats() {
                fetch('/api/platform_stats')
                    .then(response => response.json())
                    .then(data => {
                        const ctx = document.getElementById('platformChart').getContext('2d');
                        new Chart(ctx, {
                            type: 'bar',
                            data: {
                                labels: Object.keys(data),
                                datasets: [{
                                    label: 'Message Count',
                                    data: Object.values(data),
                                    backgroundColor: [
                                        'rgba(79, 70, 229, 0.8)',
                                        'rgba(16, 185, 129, 0.8)',
                                        'rgba(236, 72, 153, 0.8)',
                                        'rgba(245, 158, 11, 0.8)'
                                    ],
                                    borderColor: [
                                        'rgba(79, 70, 229, 1)',
                                        'rgba(16, 185, 129, 1)',
                                        'rgba(236, 72, 153, 1)',
                                        'rgba(245, 158, 11, 1)'
                                    ],
                                    borderWidth: 1
                                }]
                            },
                            options: {
                                responsive: true,
                                maintainAspectRatio: false,
                                plugins: {
                                    legend: {
                                        display: false
                                    },
                                    tooltip: {
                                        backgroundColor: 'rgba(0, 0, 0, 0.8)',
                                        padding: 10,
                                        titleFont: {
                                            size: 14,
                                            family: 'Poppins'
                                        },
                                        bodyFont: {
                                            size: 13,
                                            family: 'Poppins'
                                        }
                                    }
                                },
                                scales: {
                                    y: {
                                        beginAtZero: true,
                                        grid: {
                                            display: true,
                                            color: 'rgba(0, 0, 0, 0.05)'
                                        }
                                    },
                                    x: {
                                        grid: {
                                            display: false
                                        }
                                    }
                                },
                                animation: {
                                    duration: 1500,
                                    easing: 'easeOutQuart'
                                }
                            }
                        });
                    });
            }
            
            // Content type chart
            function loadContentTypeStats() {
                fetch('/api/content_type_stats')
                    .then(response => response.json())
                    .then(data => {
                        const ctx = document.getElementById('contentTypeChart').getContext('2d');
                        new Chart(ctx, {
                            type: 'doughnut',
                            data: {
                                labels: Object.keys(data),
                                datasets: [{
                                    data: Object.values(data),
                                    backgroundColor: [
                                        'rgba(79, 70, 229, 0.8)',
                                        'rgba(16, 185, 129, 0.8)',
                                        'rgba(236, 72, 153, 0.8)',
                                        'rgba(245, 158, 11, 0.8)'
                                    ],
                                    borderColor: [
                                        'rgba(79, 70, 229, 1)',
                                        'rgba(16, 185, 129, 1)',
                                        'rgba(236, 72, 153, 1)',
                                        'rgba(245, 158, 11, 1)'
                                    ],
                                    borderWidth: 1
                                }]
                            },
                            options: {
                                responsive: true,
                                maintainAspectRatio: false,
                                plugins: {
                                    legend: {
                                        position: 'bottom',
                                        labels: {
                                            font: {
                                                family: 'Poppins',
                                                size: 12
                                            },
                                            padding: 20
                                        }
                                    },
                                    tooltip: {
                                        backgroundColor: 'rgba(0, 0, 0, 0.8)',
                                        padding: 10,
                                        titleFont: {
                                            size: 14,
                                            family: 'Poppins'
                                        },
                                        bodyFont: {
                                            size: 13,
                                            family: 'Poppins'
                                        }
                                    }
                                },
                                animation: {
                                    animateRotate: true,
                                    animateScale: true,
                                    duration: 1500,
                                    easing: 'easeOutQuart'
                                },
                                cutout: '65%'
                            }
                        });
                    });
            }
            
            // Metrics chart
            function loadMetrics() {
                fetch('/api/metrics')
                    .then(response => response.json())
                    .then(data => {
                        // Transform data for radar chart
                        const metrics = {};
                        data.forEach(item => {
                            metrics[item.metric] = item.value;
                        });
                        
                        const ctx = document.getElementById('metricsChart').getContext('2d');
                        new Chart(ctx, {
                            type: 'radar',
                            data: {
                                labels: Object.keys(metrics),
                                datasets: [{
                                    label: 'Cognitive Metrics',
                                    data: Object.values(metrics),
                                    backgroundColor: 'rgba(67, 97, 238, 0.2)',
                                    borderColor: 'rgba(67, 97, 238, 1)',
                                    borderWidth: 2,
                                    pointBackgroundColor: 'rgba(67, 97, 238, 1)',
                                    pointBorderColor: '#fff',
                                    pointHoverBackgroundColor: '#fff',
                                    pointHoverBorderColor: 'rgba(67, 97, 238, 1)'
                                }]
                            },
                            options: {
                                responsive: true,
                                maintainAspectRatio: false,
                                elements: {
                                    line: {
                                        tension: 0.4
                                    }
                                },
                                plugins: {
                                    legend: {
                                        display: false
                                    },
                                    tooltip: {
                                        backgroundColor: 'rgba(0, 0, 0, 0.8)',
                                        padding: 10,
                                        titleFont: {
                                            size: 14,
                                            family: 'Poppins'
                                        },
                                        bodyFont: {
                                            size: 13,
                                            family: 'Poppins'
                                        }
                                    }
                                },
                                scales: {
                                    r: {
                                        angleLines: {
                                            display: true,
                                            color: 'rgba(0, 0, 0, 0.05)'
                                        },
                                        grid: {
                                            color: 'rgba(0, 0, 0, 0.05)'
                                        },
                                        ticks: {
                                            backdropColor: 'transparent',
                                            font: {
                                                family: 'Poppins',
                                                size: 10
                                            }
                                        },
                                        pointLabels: {
                                            font: {
                                                family: 'Poppins',
                                                size: 12
                                            }
                                        },
                                        suggestedMin: 0,
                                        suggestedMax: 1
                                    }
                                },
                                animation: {
                                    duration: 1500,
                                    easing: 'easeOutQuart'
                                }
                            }
                        });
                    });
            }
            
            // Daily brief
            function loadDailyBrief() {
                const dateSelector = document.getElementById('dateSelector');
                const today = new Date().toISOString().split('T')[0];
                dateSelector.value = today;
                
                function fetchBrief(date) {
                    fetch(`/api/daily_brief?date=${date}`)
                        .then(response => response.json())
                        .then(data => {
                            const briefContainer = document.getElementById('dailyBrief');
                            
                            if (data.length === 0) {
                                briefContainer.innerHTML = '<div class="alert alert-info">No messages for this date.</div>';
                                return;
                            }
                            
                            let html = '<div class="table-responsive"><table class="table table-hover"><thead><tr><th>Time</th><th>Platform</th><th>Message</th><th>Summary</th></tr></thead><tbody>';
                            
                            data.forEach(item => {
                                const time = new Date(item.message.timestamp).toLocaleTimeString();
                                const platform = item.message.platform;
                                const message = item.message.message_text;
                                const summary = item.summary.summary;
                                
                                let platformBadge = '';
                                if (platform === 'email') {
                                    platformBadge = '<span class="platform-badge email"><i class="fas fa-envelope"></i> Email</span>';
                                } else if (platform === 'whatsapp') {
                                    platformBadge = '<span class="platform-badge whatsapp"><i class="fab fa-whatsapp"></i> WhatsApp</span>';
                                } else if (platform === 'instagram') {
                                    platformBadge = '<span class="platform-badge instagram"><i class="fab fa-instagram"></i> Instagram</span>';
                                } else {
                                    platformBadge = `<span class="platform-badge">${platform}</span>`;
                                }
                                
                                html += `<tr>
                                    <td>${time}</td>
                                    <td>${platformBadge}</td>
                                    <td>${message.substring(0, 50)}${message.length > 50 ? '...' : ''}</td>
                                    <td>${summary}</td>
                                </tr>`;
                            });
                            
                            html += '</tbody></table></div>';
                            briefContainer.innerHTML = html;
                        });
                }
                
                fetchBrief(today);
                
                dateSelector.addEventListener('change', function() {
                    fetchBrief(this.value);
                });
            }
            
            // Initialize all charts and data
            document.addEventListener('DOMContentLoaded', function() {
                loadDashboardStats();
                loadPlatformStats();
                loadContentTypeStats();
                loadMetrics();
                loadDailyBrief();
                
                // Add animation to cards on scroll
                const observer = new IntersectionObserver((entries) => {
                    entries.forEach(entry => {
                        if (entry.isIntersecting) {
                            entry.target.classList.add('fade-in');
                            observer.unobserve(entry.target);
                        }
                    });
                }, { threshold: 0.1 });
                
                document.querySelectorAll('.card:not(.fade-in)').forEach(card => {
                    observer.observe(card);
                });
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
