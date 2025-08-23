"""Dashboard for Visual Memory Agent

This module provides visualization and reporting capabilities for the Visual Memory Agent,
including image statistics, tag distribution, and reinforcement learning metrics.
"""

import sqlite3
import json
from datetime import datetime, timedelta
import os
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import numpy as np
from typing import List, Dict, Any, Optional, Tuple, Set
import io
import base64
from wordcloud import WordCloud
import pandas as pd

class VisualMemoryDashboard:
    """
    Dashboard for Visual Memory Agent with visualization and reporting capabilities
    """
    
    def __init__(self, db_path: str = "unified_context.db"):
        """
        Initialize the Visual Memory Dashboard
        
        Args:
            db_path: Path to the SQLite database
        """
        self.db_path = db_path
    
    def get_image_stats(self, days: int = 30) -> Dict[str, Any]:
        """
        Get image statistics for the specified time period
        
        Args:
            days: Number of days to include in statistics
            
        Returns:
            Dictionary of image statistics
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Get total image count
        c.execute("""
        SELECT COUNT(*) FROM visual_tags
        WHERE timestamp >= ?
        """, (start_date.isoformat(),))
        
        total_images = c.fetchone()[0]
        
        # Get image count by platform
        c.execute("""
        SELECT m.platform, COUNT(*) 
        FROM visual_tags v
        JOIN messages m ON v.message_id = m.message_id
        WHERE v.timestamp >= ?
        GROUP BY m.platform
        """, (start_date.isoformat(),))
        
        platform_counts = dict(c.fetchall())
        
        # Get image count by category (based on tags)
        c.execute("SELECT tags FROM visual_tags WHERE timestamp >= ?", (start_date.isoformat(),))
        results = c.fetchall()
        
        category_counts = {}
        for result in results:
            if result[0]:
                tags = json.loads(result[0])
                for tag in tags:
                    category_counts[tag] = category_counts.get(tag, 0) + 1
        
        # Get image count by day
        c.execute("""
        SELECT DATE(timestamp), COUNT(*) 
        FROM visual_tags
        WHERE timestamp >= ?
        GROUP BY DATE(timestamp)
        ORDER BY DATE(timestamp)
        """, (start_date.isoformat(),))
        
        daily_counts = dict(c.fetchall())
        
        conn.close()
        
        return {
            'total_images': total_images,
            'platform_counts': platform_counts,
            'category_counts': category_counts,
            'daily_counts': daily_counts
        }
    
    def generate_tag_distribution_chart(self, limit: int = 20) -> str:
        """
        Generate a bar chart of tag distribution
        
        Args:
            limit: Maximum number of tags to include
            
        Returns:
            Base64-encoded PNG image of the chart
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute("SELECT tags FROM visual_tags")
        results = c.fetchall()
        conn.close()
        
        # Count tag occurrences
        tag_counts = {}
        for result in results:
            if result[0]:
                tags = json.loads(result[0])
                for tag in tags:
                    tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        # Sort by count (descending) and take top N
        sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:limit]
        
        # Create bar chart
        plt.figure(figsize=(10, 6))
        tags, counts = zip(*sorted_tags) if sorted_tags else ([], [])
        plt.bar(tags, counts, color='skyblue')
        plt.xlabel('Tags')
        plt.ylabel('Count')
        plt.title('Tag Distribution')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        # Convert plot to base64-encoded PNG
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        plt.close()
        buf.seek(0)
        img_str = base64.b64encode(buf.read()).decode('utf-8')
        
        return img_str
    
    def generate_tag_wordcloud(self) -> str:
        """
        Generate a word cloud of tags
        
        Returns:
            Base64-encoded PNG image of the word cloud
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute("SELECT tags FROM visual_tags")
        results = c.fetchall()
        conn.close()
        
        # Count tag occurrences
        tag_counts = {}
        for result in results:
            if result[0]:
                tags = json.loads(result[0])
                for tag in tags:
                    tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        if not tag_counts:
            # Return empty image if no tags
            plt.figure(figsize=(10, 6))
            plt.text(0.5, 0.5, 'No tags available', ha='center', va='center', fontsize=20)
            plt.axis('off')
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            plt.close()
            buf.seek(0)
            img_str = base64.b64encode(buf.read()).decode('utf-8')
            
            return img_str
        
        # Generate word cloud
        wordcloud = WordCloud(width=800, height=400, background_color='white').generate_from_frequencies(tag_counts)
        
        plt.figure(figsize=(10, 6))
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.tight_layout()
        
        # Convert plot to base64-encoded PNG
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        plt.close()
        buf.seek(0)
        img_str = base64.b64encode(buf.read()).decode('utf-8')
        
        return img_str
    
    def generate_platform_distribution_chart(self) -> str:
        """
        Generate a pie chart of image distribution by platform
        
        Returns:
            Base64-encoded PNG image of the chart
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute("""
        SELECT m.platform, COUNT(*) 
        FROM visual_tags v
        JOIN messages m ON v.message_id = m.message_id
        GROUP BY m.platform
        """)
        
        results = c.fetchall()
        conn.close()
        
        if not results:
            # Return empty image if no data
            plt.figure(figsize=(8, 8))
            plt.text(0.5, 0.5, 'No platform data available', ha='center', va='center', fontsize=20)
            plt.axis('off')
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            plt.close()
            buf.seek(0)
            img_str = base64.b64encode(buf.read()).decode('utf-8')
            
            return img_str
        
        # Create pie chart
        plt.figure(figsize=(8, 8))
        platforms, counts = zip(*results)
        plt.pie(counts, labels=platforms, autopct='%1.1f%%', startangle=90, shadow=True)
        plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle
        plt.title('Image Distribution by Platform')
        plt.tight_layout()
        
        # Convert plot to base64-encoded PNG
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        plt.close()
        buf.seek(0)
        img_str = base64.b64encode(buf.read()).decode('utf-8')
        
        return img_str
    
    def generate_daily_images_chart(self, days: int = 30) -> str:
        """
        Generate a line chart of daily image counts
        
        Args:
            days: Number of days to include in the chart
            
        Returns:
            Base64-encoded PNG image of the chart
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        c.execute("""
        SELECT DATE(timestamp), COUNT(*) 
        FROM visual_tags
        WHERE timestamp >= ?
        GROUP BY DATE(timestamp)
        ORDER BY DATE(timestamp)
        """, (start_date.isoformat(),))
        
        results = c.fetchall()
        conn.close()
        
        if not results:
            # Return empty image if no data
            plt.figure(figsize=(10, 6))
            plt.text(0.5, 0.5, 'No daily data available', ha='center', va='center', fontsize=20)
            plt.axis('off')
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            plt.close()
            buf.seek(0)
            img_str = base64.b64encode(buf.read()).decode('utf-8')
            
            return img_str
        
        # Create line chart
        plt.figure(figsize=(10, 6))
        dates, counts = zip(*results)
        plt.plot(dates, counts, marker='o')
        plt.xlabel('Date')
        plt.ylabel('Number of Images')
        plt.title('Daily Image Counts')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.grid(True, linestyle='--', alpha=0.7)
        
        # Convert plot to base64-encoded PNG
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        plt.close()
        buf.seek(0)
        img_str = base64.b64encode(buf.read()).decode('utf-8')
        
        return img_str
    
    def generate_rl_accuracy_chart(self) -> str:
        """
        Generate a line chart of RL accuracy over time
        
        Returns:
            Base64-encoded PNG image of the chart
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute("""
        SELECT timestamp, feedback_type 
        FROM feedback
        ORDER BY timestamp
        """)
        
        results = c.fetchall()
        conn.close()
        
        if not results:
            # Return empty image if no data
            plt.figure(figsize=(10, 6))
            plt.text(0.5, 0.5, 'No feedback data available', ha='center', va='center', fontsize=20)
            plt.axis('off')
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            plt.close()
            buf.seek(0)
            img_str = base64.b64encode(buf.read()).decode('utf-8')
            
            return img_str
        
        # Calculate cumulative accuracy
        timestamps = []
        accuracies = []
        total = 0
        correct = 0
        
        for timestamp, feedback_type in results:
            total += 1
            if feedback_type == 'thumbs_up':
                correct += 1
            
            accuracy = correct / total
            timestamps.append(timestamp)
            accuracies.append(accuracy)
        
        # Create line chart
        plt.figure(figsize=(10, 6))
        plt.plot(timestamps, accuracies, marker='o')
        plt.xlabel('Time')
        plt.ylabel('Accuracy')
        plt.title('RL Accuracy Over Time')
        plt.ylim(0, 1.0)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.grid(True, linestyle='--', alpha=0.7)
        
        # Convert plot to base64-encoded PNG
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        plt.close()
        buf.seek(0)
        img_str = base64.b64encode(buf.read()).decode('utf-8')
        
        return img_str
    
    def generate_confusion_matrix(self) -> str:
        """
        Generate a confusion matrix visualization for tag predictions
        
        Returns:
            Base64-encoded PNG image of the confusion matrix
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Get all wrong_category feedback entries
        c.execute("""
        SELECT media_url, corrected_tags FROM feedback
        WHERE feedback_type = 'wrong_category' AND corrected_tags IS NOT NULL
        """)
        
        feedback_results = c.fetchall()
        
        if not feedback_results:
            # Return empty image if no data
            plt.figure(figsize=(10, 8))
            plt.text(0.5, 0.5, 'No confusion matrix data available', ha='center', va='center', fontsize=20)
            plt.axis('off')
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            plt.close()
            buf.seek(0)
            img_str = base64.b64encode(buf.read()).decode('utf-8')
            
            return img_str
        
        # Get original tags for these media URLs
        media_urls = [url for url, _ in feedback_results]
        placeholders = ','.join(['?'] * len(media_urls))
        
        c.execute(f"""
        SELECT media_url, tags FROM visual_tags
        WHERE media_url IN ({placeholders})
        """, media_urls)
        
        original_tags_results = c.fetchall()
        conn.close()
        
        # Create mapping of media_url to original tags
        original_tags = {}
        for media_url, tags_json in original_tags_results:
            original_tags[media_url] = json.loads(tags_json) if tags_json else []
        
        # Create confusion matrix data
        confusion_data = {}
        all_tags = set()
        
        for media_url, corrected_tags_json in feedback_results:
            if media_url in original_tags:
                orig_tags = original_tags[media_url]
                corr_tags = json.loads(corrected_tags_json) if corrected_tags_json else []
                
                for orig_tag in orig_tags:
                    if orig_tag not in confusion_data:
                        confusion_data[orig_tag] = {}
                    
                    for corr_tag in corr_tags:
                        if corr_tag not in confusion_data[orig_tag]:
                            confusion_data[orig_tag][corr_tag] = 0
                        
                        confusion_data[orig_tag][corr_tag] += 1
                        all_tags.add(orig_tag)
                        all_tags.add(corr_tag)
        
        if not confusion_data or not all_tags:
            # Return empty image if no usable data
            plt.figure(figsize=(10, 8))
            plt.text(0.5, 0.5, 'Insufficient data for confusion matrix', ha='center', va='center', fontsize=20)
            plt.axis('off')
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            plt.close()
            buf.seek(0)
            img_str = base64.b64encode(buf.read()).decode('utf-8')
            
            return img_str
        
        # Convert to sorted list of tags
        all_tags = sorted(list(all_tags))
        
        # Create matrix
        matrix = np.zeros((len(all_tags), len(all_tags)))
        
        for i, orig_tag in enumerate(all_tags):
            if orig_tag in confusion_data:
                for j, corr_tag in enumerate(all_tags):
                    if corr_tag in confusion_data[orig_tag]:
                        matrix[i, j] = confusion_data[orig_tag][corr_tag]
        
        # Create heatmap
        plt.figure(figsize=(12, 10))
        plt.imshow(matrix, interpolation='nearest', cmap=plt.cm.Blues)
        plt.title('Tag Confusion Matrix')
        plt.colorbar()
        
        # Add labels
        tick_marks = np.arange(len(all_tags))
        plt.xticks(tick_marks, all_tags, rotation=45, ha='right')
        plt.yticks(tick_marks, all_tags)
        
        # Add values to cells
        for i in range(len(all_tags)):
            for j in range(len(all_tags)):
                if matrix[i, j] > 0:
                    plt.text(j, i, int(matrix[i, j]), ha='center', va='center')
        
        plt.xlabel('Corrected Tags')
        plt.ylabel('Original Tags')
        plt.tight_layout()
        
        # Convert plot to base64-encoded PNG
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        plt.close()
        buf.seek(0)
        img_str = base64.b64encode(buf.read()).decode('utf-8')
        
        return img_str
    
    def generate_visual_diary(self, start_date: str = None, end_date: str = None, 
                             tags: List[str] = None, limit: int = 20) -> str:
        """
        Generate a visual diary report in HTML format
        
        Args:
            start_date: Start date in ISO format (YYYY-MM-DD)
            end_date: End date in ISO format (YYYY-MM-DD)
            tags: List of tags to filter by
            limit: Maximum number of images to include
            
        Returns:
            HTML string of the visual diary
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Build query based on filters
        query = """
        SELECT v.media_url, v.tags, v.timestamp, m.platform, m.message_text
        FROM visual_tags v
        JOIN messages m ON v.message_id = m.message_id
        WHERE 1=1
        """
        
        params = []
        
        if start_date:
            query += " AND v.timestamp >= ?"
            if len(start_date) == 10:  # YYYY-MM-DD format
                start_date += 'T00:00:00'
            params.append(start_date)
        
        if end_date:
            query += " AND v.timestamp <= ?"
            if len(end_date) == 10:  # YYYY-MM-DD format
                end_date += 'T23:59:59'
            params.append(end_date)
        
        if tags:
            tag_conditions = []
            for tag in tags:
                tag_conditions.append("v.tags LIKE ?")
                params.append(f'%"{tag}"%')
            
            query += " AND (" + " OR ".join(tag_conditions) + ")"
        
        query += " ORDER BY v.timestamp DESC LIMIT ?"
        params.append(limit)
        
        c.execute(query, params)
        results = c.fetchall()
        conn.close()
        
        # Generate HTML report
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Visual Memory Diary</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                h1 { color: #333; }
                .image-card { border: 1px solid #ddd; margin: 10px 0; padding: 15px; border-radius: 5px; }
                .image-card img { max-width: 300px; max-height: 300px; }
                .image-info { margin-top: 10px; }
                .tags { margin-top: 5px; }
                .tag { background-color: #f0f0f0; padding: 3px 8px; border-radius: 10px; margin-right: 5px; font-size: 12px; }
                .timestamp { color: #666; font-size: 12px; }
                .platform { font-weight: bold; color: #333; }
                .message { margin-top: 5px; font-style: italic; color: #555; }
            </style>
        </head>
        <body>
            <h1>Visual Memory Diary</h1>
        """
        
        # Add filter information
        filter_info = "<div class='filter-info'><p>Filters: "
        if start_date and end_date:
            filter_info += f"Date range: {start_date.split('T')[0]} to {end_date.split('T')[0]}, "
        elif start_date:
            filter_info += f"From {start_date.split('T')[0]}, "
        elif end_date:
            filter_info += f"Until {end_date.split('T')[0]}, "
        
        if tags:
            filter_info += f"Tags: {', '.join(tags)}, "
        
        filter_info += f"Limit: {limit}</p></div>"
        html += filter_info
        
        # Add image cards
        for media_url, tags_json, timestamp, platform, message_text in results:
            tags = json.loads(tags_json) if tags_json else []
            
            html += f"""
            <div class='image-card'>
                <img src='{media_url}' alt='Image' onerror="this.onerror=null; this.src='https://via.placeholder.com/300x200?text=Image+Not+Available';">
                <div class='image-info'>
                    <div class='platform'>{platform}</div>
                    <div class='timestamp'>{timestamp}</div>
                    <div class='tags'>
            """
            
            for tag in tags:
                html += f"<span class='tag'>{tag}</span>"
            
            html += "</div>"
            
            if message_text:
                html += f"<div class='message'>{message_text}</div>"
            
            html += "</div></div>"
        
        html += """
        </body>
        </html>
        """
        
        return html

# For testing
if __name__ == "__main__":
    dashboard = VisualMemoryDashboard()
    
    # Test getting image stats
    print("\nImage stats:")
    stats = dashboard.get_image_stats()
    print(stats)
    
    # Test generating tag distribution chart
    print("\nGenerating tag distribution chart...")
    chart = dashboard.generate_tag_distribution_chart()
    print(f"Chart generated: {len(chart)} bytes")
    
    # Test generating visual diary
    print("\nGenerating visual diary...")
    diary = dashboard.generate_visual_diary()
    print(f"Diary generated: {len(diary)} bytes")