import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
import numpy as np

# Add the parent directory to the path so we can import the modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core import db_connector
from agents.sankalp_cognitiveagent.agent_synth import AgentSynth
from agents.sankalp_cognitiveagent.data_engine import RealisticDataEngine
from agents.sankalp_cognitiveagent.rl_feedback import FeedbackQLearning
from agents.sankalp_cognitiveagent.scenario_generator import ScenarioGenerator
from agents.sankalp_cognitiveagent.data_quality import DataQualityScorer

class UnifiedDashboard:
    def __init__(self):
        self.agent_synth = AgentSynth()
        self.setup_session_state()
        
    def setup_session_state(self):
        """Initialize session state variables"""
        if 'current_data' not in st.session_state:
            st.session_state.current_data = None
        if 'reference_data' not in st.session_state:
            st.session_state.reference_data = None
        if 'feedback_count' not in st.session_state:
            st.session_state.feedback_count = 0
        if 'selected_tab' not in st.session_state:
            st.session_state.selected_tab = "Message Table"
        if 'uploaded_json' not in st.session_state:
            st.session_state.uploaded_json = None
            
    def run(self):
        """Run the Streamlit dashboard application"""
        st.set_page_config(
            page_title='Unified Context AI System Dashboard',
            page_icon='🧠',
            layout='wide'
        )
        
        st.sidebar.title('Unified Context AI System')
        st.sidebar.image('https://via.placeholder.com/150x150.png?text=AI+System', width=150)
        
        # Navigation
        tab = st.sidebar.radio(
            "Dashboard Sections",
            ["Message Table", "Visual Content", "Cognitive Metrics", "Synthetic Data Inspector", "Flow Simulation"]
        )
        
        st.session_state.selected_tab = tab
        
        # Display the selected tab
        if tab == "Message Table":
            self.render_message_table()
        elif tab == "Visual Content":
            self.render_visual_content()
        elif tab == "Cognitive Metrics":
            self.render_cognitive_metrics()
        elif tab == "Synthetic Data Inspector":
            self.render_synthetic_data_inspector()
        elif tab == "Flow Simulation":
            self.render_flow_simulation()
    
    def render_message_table(self):
        """Render the message table section"""
        st.title("Message Table")
        
        # Date filter
        col1, col2 = st.columns([1, 3])
        with col1:
            date = st.date_input("Select Date", datetime.now())
        
        # Connect to database and get messages
        try:
            conn = db_connector.sqlite3.connect(db_connector.DB_PATH)
            query = """
            SELECT m.message_id, m.timestamp, m.platform, m.content_type, m.content, 
                   s.summary, i.intent_type, i.urgency_score, r.response_text
            FROM messages m
            LEFT JOIN summaries s ON m.message_id = s.message_id
            LEFT JOIN intents i ON m.message_id = i.message_id
            LEFT JOIN responses r ON m.message_id = r.message_id
            WHERE DATE(m.timestamp) = ?
            ORDER BY m.timestamp DESC
            """
            
            df = pd.read_sql_query(query, conn, params=(date.strftime('%Y-%m-%d'),))
            conn.close()
            
            if len(df) == 0:
                st.info("No messages found for the selected date. Showing sample data instead.")
                # Generate sample data
                df = self.generate_sample_message_data()
        except Exception as e:
            st.warning(f"Could not connect to database: {e}. Showing sample data instead.")
            df = self.generate_sample_message_data()
        
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            platform_filter = st.multiselect(
                "Filter by Platform",
                options=df['platform'].unique(),
                default=df['platform'].unique()
            )
        
        with col2:
            urgency_filter = st.slider(
                "Minimum Urgency Score",
                0.0, 1.0, 0.0, 0.1
            )
        
        with col3:
            content_type_filter = st.multiselect(
                "Filter by Content Type",
                options=df['content_type'].unique(),
                default=df['content_type'].unique()
            )
        
        # Apply filters
        filtered_df = df[
            (df['platform'].isin(platform_filter)) &
            (df['urgency_score'] >= urgency_filter) &
            (df['content_type'].isin(content_type_filter))
        ]
        
        # Display the table
        st.dataframe(
            filtered_df,
            column_config={
                "message_id": st.column_config.TextColumn("ID"),
                "timestamp": st.column_config.DatetimeColumn("Time"),
                "platform": st.column_config.TextColumn("Platform"),
                "content_type": st.column_config.TextColumn("Type"),
                "content": st.column_config.TextColumn("Message"),
                "summary": st.column_config.TextColumn("Summary"),
                "intent_type": st.column_config.TextColumn("Intent"),
                "urgency_score": st.column_config.ProgressColumn("Urgency", format="%.2f", min_value=0, max_value=1),
                "response_text": st.column_config.TextColumn("Response")
            },
            use_container_width=True,
            hide_index=True
        )
        
        # Summary statistics
        st.subheader("Message Statistics")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Messages", len(filtered_df))
        
        with col2:
            platform_counts = filtered_df['platform'].value_counts()
            fig = px.pie(values=platform_counts.values, names=platform_counts.index, title="Platform Distribution")
            st.plotly_chart(fig, use_container_width=True)
        
        with col3:
            content_type_counts = filtered_df['content_type'].value_counts()
            fig = px.bar(x=content_type_counts.index, y=content_type_counts.values, title="Content Types")
            st.plotly_chart(fig, use_container_width=True)
        
        with col4:
            intent_counts = filtered_df['intent_type'].value_counts()
            fig = px.bar(x=intent_counts.index, y=intent_counts.values, title="Intent Types")
            st.plotly_chart(fig, use_container_width=True)
    
    def render_visual_content(self):
        """Render the visual content section"""
        st.title("Visual Content Gallery")
        
        # Connect to database and get visual content
        try:
            conn = db_connector.sqlite3.connect(db_connector.DB_PATH)
            query = """
            SELECT v.visual_id, v.message_id, v.timestamp, v.visual_type, v.visual_url, v.tags, m.platform
            FROM visuals v
            JOIN messages m ON v.message_id = m.message_id
            ORDER BY v.timestamp DESC
            LIMIT 50
            """
            
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            if len(df) == 0:
                st.info("No visual content found. Showing sample data instead.")
                df = self.generate_sample_visual_data()
        except Exception as e:
            st.warning(f"Could not connect to database: {e}. Showing sample data instead.")
            df = self.generate_sample_visual_data()
        
        # Search and filter
        col1, col2, col3 = st.columns(3)
        
        with col1:
            search_term = st.text_input("Search by tag")
        
        with col2:
            date_range = st.date_input("Date range", [datetime.now() - timedelta(days=7), datetime.now()])
        
        with col3:
            platform_filter = st.multiselect(
                "Filter by Platform",
                options=df['platform'].unique(),
                default=df['platform'].unique()
            )
        
        # Apply filters
        filtered_df = df[df['platform'].isin(platform_filter)]
        
        if search_term:
            filtered_df = filtered_df[filtered_df['tags'].str.contains(search_term, case=False)]
        
        # Display gallery
        st.subheader("Media Gallery")
        
        # Display in a grid
        cols = st.columns(4)
        for i, (_, row) in enumerate(filtered_df.iterrows()):
            with cols[i % 4]:
                st.image("https://via.placeholder.com/300x200.png?text=Visual+Content", caption=f"ID: {row['visual_id']}")
                st.write(f"**Tags:** {row['tags']}")
                st.write(f"**Platform:** {row['platform']}")
                st.write(f"**Date:** {row['timestamp']}")
    
    def render_cognitive_metrics(self):
        """Render the cognitive metrics section"""
        st.title("Cognitive Metrics Dashboard")
        
        # Date range selector
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", datetime.now() - timedelta(days=30))
        with col2:
            end_date = st.date_input("End Date", datetime.now())
        
        # Connect to database and get metrics
        try:
            conn = db_connector.sqlite3.connect(db_connector.DB_PATH)
            query = """
            SELECT cm.message_id, cm.timestamp, cm.summary_score, cm.intent_score, cm.response_score, 
                   cm.overall_score, m.platform
            FROM cognitive_metrics cm
            JOIN messages m ON cm.message_id = m.message_id
            WHERE DATE(cm.timestamp) BETWEEN ? AND ?
            ORDER BY cm.timestamp
            """
            
            df = pd.read_sql_query(query, conn, params=(start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
            conn.close()
            
            if len(df) == 0:
                st.info("No metrics found for the selected date range. Showing sample data instead.")
                df = self.generate_sample_metrics_data(start_date, end_date)
        except Exception as e:
            st.warning(f"Could not connect to database: {e}. Showing sample data instead.")
            df = self.generate_sample_metrics_data(start_date, end_date)
        
        # Summarization accuracy over time
        st.subheader("Summarization Accuracy Over Time")
        fig = px.line(
            df, 
            x='timestamp', 
            y='summary_score',
            title='Summarization Accuracy Trend',
            labels={'summary_score': 'Accuracy Score', 'timestamp': 'Date'}
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Response quality per agent
        st.subheader("Response Quality by Agent")
        
        # For demo, we'll simulate different agents
        agent_df = pd.DataFrame({
            'agent': ['Seeya', 'Shantanu', 'Noopur', 'Atharva', 'Sankalp'],
            'response_score': [0.92, 0.88, 0.95, 0.87, 0.91]
        })
        
        fig = px.bar(
            agent_df,
            x='agent',
            y='response_score',
            title='Response Quality by Agent',
            labels={'response_score': 'Quality Score', 'agent': 'Agent'}
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # RL reward curves
        st.subheader("RL Reward Curves")
        
        # Generate sample RL data
        rl_data = self.generate_sample_rl_data()
        
        fig = px.line(
            rl_data,
            x='episode',
            y=['reward', 'moving_avg'],
            title='RL Agent Reward Over Episodes',
            labels={'value': 'Reward', 'episode': 'Episode', 'variable': 'Metric'},
            color_discrete_map={'reward': 'lightblue', 'moving_avg': 'darkblue'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    def render_synthetic_data_inspector(self):
        """Render the synthetic data inspector section"""
        st.title("Synthetic Data Inspector")
        
        # Sidebar controls for data generation
        with st.sidebar:
            st.header("Data Generation Controls")
            
            # Data generation parameters
            data_size = st.number_input('Dataset Size', min_value=10, max_value=1000, value=100)
            
            # Scenario selection
            scenarios = self.agent_synth.scenario_gen.list_scenarios()
            scenario_options = ['None'] + [s['name'] for s in scenarios]
            selected_scenario = st.selectbox(
                'Select Scenario',
                options=scenario_options,
                format_func=lambda x: x if x == 'None' else next(
                    s['description'] for s in scenarios if s['name'] == x
                )
            )
            
            # Generate button
            if st.button('Generate Data'):
                scenario_name = None if selected_scenario == 'None' else selected_scenario
                st.session_state.current_data = self.agent_synth.generate_data(
                    data_size,
                    scenario_name
                )
                st.session_state.feedback_count = 0
            
            st.divider()
            
            # Reference data upload
            st.subheader('Reference Data')
            uploaded_file = st.file_uploader(
                'Upload reference dataset',
                type=['csv']
            )
            if uploaded_file is not None:
                try:
                    reference_data = pd.read_csv(uploaded_file)
                    st.session_state.reference_data = reference_data
                    st.success(f"Loaded reference data with {len(reference_data)} rows and {len(reference_data.columns)} columns")
                    self.agent_synth.set_reference_data(reference_data)
                except Exception as e:
                    st.error(f"Error loading reference data: {e}")
        
        # Main content area
        if st.session_state.current_data is None:
            st.info('Generate data using the sidebar controls to get started.')
            return
        
        # Data preview
        st.subheader('Generated Data Preview')
        st.dataframe(
            st.session_state.current_data,
            use_container_width=True
        )
        
        # Feedback interface
        st.subheader("Feedback")
        col1, col2 = st.columns(2)
        with col1:
            if st.button('👍 Like', use_container_width=True):
                self.agent_synth.process_feedback(
                    f'batch_{st.session_state.feedback_count}',
                    'positive'
                )
                st.session_state.feedback_count += 1
                st.success('Positive feedback recorded!')
        
        with col2:
            if st.button('👎 Dislike', use_container_width=True):
                comment = st.text_input('What could be improved?')
                self.agent_synth.process_feedback(
                    f'batch_{st.session_state.feedback_count}',
                    'negative',
                    comment
                )
                st.session_state.feedback_count += 1
                st.error('Negative feedback recorded.')
        
        # Quality metrics
        st.subheader('Data Quality Metrics')
        quality_report = self.agent_synth.get_quality_report(st.session_state.current_data)
        
        # Display overall score with gauge chart
        fig = px.indicator(
            mode='gauge+number',
            value=quality_report['overall_score'] * 100,
            title='Overall Quality Score',
            domain={'x': [0, 1], 'y': [0, 1]},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': 'darkblue'},
                'steps': [
                    {'range': [0, 50], 'color': 'red'},
                    {'range': [50, 75], 'color': 'yellow'},
                    {'range': [75, 100], 'color': 'green'}
                ]
            }
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Component scores
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(
                'Distribution Match',
                f"{quality_report['components']['distribution_match']*100:.1f}%"
            )
        with col2:
            st.metric(
                'Acceptance Rate',
                f"{quality_report['components']['acceptance_rate']*100:.1f}%"
            )
        with col3:
            st.metric(
                'Reward Ratio',
                f"{quality_report['components']['reward_ratio']*100:.1f}%"
            )
        
        # Field-specific scores
        st.subheader('Field Quality Scores')
        field_scores = pd.DataFrame(
            quality_report['field_scores'].items(),
            columns=['Field', 'Score']
        )
        fig = px.bar(
            field_scores,
            x='Field',
            y='Score',
            title='Quality Score by Field',
            labels={'Score': 'Quality Score', 'Field': 'Data Field'}
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Recommendations
        st.subheader('Recommendations')
        for rec in quality_report['recommendations']:
            st.info(rec)
    
    def render_flow_simulation(self):
        """Render the end-to-end flow simulation section"""
        st.title("End-to-End Flow Simulation")
        
        # Upload JSON messages
        uploaded_file = st.file_uploader("Upload JSON messages", type=['json'])
        
        if uploaded_file is not None:
            try:
                data = json.load(uploaded_file)
                st.session_state.uploaded_json = data
                st.success(f"Loaded JSON data with {len(data)} messages")
            except Exception as e:
                st.error(f"Error loading JSON data: {e}")
        
        if st.session_state.uploaded_json is None:
            st.info("Upload a JSON file to simulate message flow")
            
            # Sample JSON structure
            st.subheader("Expected JSON Format")
            sample_json = {
                "messages": [
                    {
                        "id": "msg1",
                        "platform": "email",
                        "content": "Sample email content",
                        "timestamp": "2023-07-01T10:30:00"
                    }
                ]
            }
            st.json(sample_json)
            return
        
        # Process flow
        st.subheader("Message Flow Visualization")
        
        # Display flow diagram
        st.graphviz_chart('''
        digraph {
            rankdir=LR;
            node [shape=box, style=filled, fillcolor=lightblue];
            
            Input [label="Input Message"];
            Parth [label="Parth\nIngestion Agent"];
            Router [label="Message Router"];
            Seeya [label="Seeya\nSummarizer"];
            Shantanu [label="Shantanu\nInsightCore"];
            Noopur [label="Noopur\nResponder"];
            Atharva [label="Atharva\nVisual Memory"];
            Sankalp [label="Sankalp\nCognitive Agent"];
            Yash [label="Yash\nAgentSynth"];
            Nilesh [label="Nilesh\nRL Agent"];
            DB [label="Database"];
            
            Input -> Parth;
            Parth -> Router;
            Router -> Seeya;
            Seeya -> Shantanu;
            Shantanu -> Noopur;
            Noopur -> DB;
            
            Router -> Atharva [style=dashed];
            Atharva -> DB [style=dashed];
            
            Router -> Sankalp [style=dashed];
            Router -> Yash [style=dashed];
            Router -> Nilesh [style=dashed];
            
            Sankalp -> DB [style=dashed];
            Yash -> DB [style=dashed];
            Nilesh -> DB [style=dashed];
        }
        ''')
        
        # Display agent outputs
        st.subheader("Agent Outputs")
        
        # Simulate processing for the first message
        message = st.session_state.uploaded_json["messages"][0] if "messages" in st.session_state.uploaded_json else st.session_state.uploaded_json[0]
        
        # Create tabs for each agent's output
        tabs = st.tabs(["Parth", "Seeya", "Shantanu", "Noopur", "Atharva", "Sankalp", "Yash", "Nilesh"])
        
        with tabs[0]:
            st.write("**Ingestion Agent Output:**")
            st.json({
                "normalized_message": {
                    "id": message.get("id", "unknown"),
                    "platform": message.get("platform", "unknown"),
                    "content": message.get("content", ""),
                    "timestamp": message.get("timestamp", datetime.now().isoformat()),
                    "metadata": {
                        "source": "simulation",
                        "processed_at": datetime.now().isoformat()
                    }
                }
            })
        
        with tabs[1]:
            st.write("**Summarizer Output:**")
            st.json({
                "message_id": message.get("id", "unknown"),
                "summary": f"This is a simulated summary of the {message.get('platform', 'unknown')} message.",
                "confidence": 0.92,
                "processing_time": "0.45s"
            })
        
        with tabs[2]:
            st.write("**InsightCore Output:**")
            st.json({
                "message_id": message.get("id", "unknown"),
                "intent": "information_request",
                "entities": ["product", "pricing"],
                "sentiment": "neutral",
                "urgency": 0.65,
                "context": {
                    "related_messages": [],
                    "user_history": "limited interaction"
                }
            })
        
        with tabs[3]:
            st.write("**Smart Responder Output:**")
            st.json({
                "message_id": message.get("id", "unknown"),
                "response": f"Thank you for your {message.get('platform', 'message')}. We've received your inquiry about our products and pricing. A team member will follow up with detailed information shortly.",
                "response_type": "auto",
                "confidence": 0.88,
                "suggested_actions": ["schedule_followup", "send_pricing_pdf"]
            })
        
        with tabs[4]:
            st.write("**Visual Memory Output:**")
            st.json({
                "message_id": message.get("id", "unknown"),
                "visual_processing": "not_applicable",
                "reason": "No visual content detected in message"
            })
        
        with tabs[5]:
            st.write("**Cognitive Agent Output:**")
            st.json({
                "message_id": message.get("id", "unknown"),
                "cognitive_metrics": {
                    "attention_score": 0.78,
                    "comprehension_score": 0.82,
                    "response_quality": 0.85
                },
                "improvement_suggestions": ["Add more context about product features"]
            })
        
        with tabs[6]:
            st.write("**AgentSynth Output:**")
            st.json({
                "message_id": message.get("id", "unknown"),
                "synthetic_data_generated": False,
                "reason": "No synthetic data generation triggered for this message type"
            })
        
        with tabs[7]:
            st.write("**RL Agent Output:**")
            st.json({
                "message_id": message.get("id", "unknown"),
                "action_taken": "standard_response",
                "reward": 0.75,
                "state_update": {
                    "current_state": "s12",
                    "next_state": "s08",
                    "q_value_update": 0.023
                }
            })
        
        # Feedback section
        st.subheader("Simulation Feedback")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("👍 Process was correct", use_container_width=True):
                st.success("Positive feedback recorded for flow simulation")
        
        with col2:
            if st.button("👎 Process needs improvement", use_container_width=True):
                feedback = st.text_area("Please describe what could be improved:")
                if st.button("Submit Feedback"):
                    st.error("Negative feedback recorded for flow simulation")
    
    def generate_sample_message_data(self):
        """Generate sample message data for demonstration"""
        now = datetime.now()
        timestamps = [(now - timedelta(hours=i)).isoformat() for i in range(10)]
        
        platforms = ["email", "whatsapp", "slack", "instagram", "twitter"]
        content_types = ["text", "image", "document", "audio"]
        intents = ["question", "complaint", "feedback", "request", "information"]
        
        data = []
        for i in range(20):
            data.append({
                "message_id": f"msg{i}",
                "timestamp": timestamps[i % len(timestamps)],
                "platform": platforms[i % len(platforms)],
                "content_type": content_types[i % len(content_types)],
                "content": f"Sample message content {i}",
                "summary": f"Summary of message {i}",
                "intent_type": intents[i % len(intents)],
                "urgency_score": round(random.random(), 2),
                "response_text": f"Response to message {i}"
            })
        
        return pd.DataFrame(data)
    
    def generate_sample_visual_data(self):
        """Generate sample visual content data for demonstration"""
        now = datetime.now()
        timestamps = [(now - timedelta(days=i)).isoformat() for i in range(20)]
        
        platforms = ["instagram", "whatsapp", "email", "twitter"]
        visual_types = ["image", "video", "chart", "diagram"]
        tag_options = ["product", "meeting", "chart", "customer", "report", "presentation", "team", "office"]
        
        data = []
        for i in range(20):
            # Generate 2-4 random tags
            num_tags = random.randint(2, 4)
            tags = ", ".join(random.sample(tag_options, num_tags))
            
            data.append({
                "visual_id": f"vis{i}",
                "message_id": f"msg{i}",
                "timestamp": timestamps[i % len(timestamps)],
                "visual_type": visual_types[i % len(visual_types)],
                "visual_url": f"https://example.com/visual{i}.jpg",
                "tags": tags,
                "platform": platforms[i % len(platforms)]
            })
        
        return pd.DataFrame(data)
    
    def generate_sample_metrics_data(self, start_date, end_date):
        """Generate sample cognitive metrics data for demonstration"""
        # Generate dates between start and end date
        delta = end_date - start_date
        dates = [(start_date + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(delta.days + 1)]
        
        platforms = ["email", "whatsapp", "slack", "instagram", "twitter"]
        
        data = []
        for i, date in enumerate(dates):
            # Generate 3 entries per day with slight variations
            for j in range(3):
                # Base scores with some randomness but trending upward over time
                time_factor = i / max(len(dates) - 1, 1)  # Normalized time (0 to 1)
                
                summary_score = 0.75 + (0.15 * time_factor) + (random.random() * 0.1 - 0.05)
                intent_score = 0.70 + (0.20 * time_factor) + (random.random() * 0.1 - 0.05)
                response_score = 0.80 + (0.10 * time_factor) + (random.random() * 0.1 - 0.05)
                
                # Ensure scores are between 0 and 1
                summary_score = max(0, min(1, summary_score))
                intent_score = max(0, min(1, intent_score))
                response_score = max(0, min(1, response_score))
                
                overall_score = (summary_score + intent_score + response_score) / 3
                
                data.append({
                    "message_id": f"msg{i}{j}",
                    "timestamp": f"{date}T{random.randint(8, 20):02d}:{random.randint(0, 59):02d}:00",
                    "summary_score": summary_score,
                    "intent_score": intent_score,
                    "response_score": response_score,
                    "overall_score": overall_score,
                    "platform": random.choice(platforms)
                })
        
        return pd.DataFrame(data)
    
    def generate_sample_rl_data(self):
        """Generate sample RL reward data for demonstration"""
        episodes = list(range(1, 101))
        
        # Generate rewards with initial exploration, then improvement, then convergence
        rewards = []
        for i in episodes:
            if i < 20:  # Exploration phase
                reward = random.uniform(0.1, 0.4)
            elif i < 60:  # Learning phase
                progress = (i - 20) / 40  # 0 to 1 as i goes from 20 to 60
                reward = 0.3 + (0.5 * progress) + random.uniform(-0.1, 0.1)
            else:  # Convergence phase
                reward = 0.8 + random.uniform(-0.05, 0.1)
            
            rewards.append(reward)
        
        # Calculate moving average
        window_size = 10
        moving_avg = []
        for i in range(len(rewards)):
            if i < window_size - 1:
                moving_avg.append(sum(rewards[:i+1]) / (i+1))
            else:
                moving_avg.append(sum(rewards[i-window_size+1:i+1]) / window_size)
        
        return pd.DataFrame({
            'episode': episodes,
            'reward': rewards,
            'moving_avg': moving_avg
        })

# Add import for random which was missing
import random

if __name__ == "__main__":
    dashboard = UnifiedDashboard()
    dashboard.run()