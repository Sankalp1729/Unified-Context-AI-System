import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from datetime import datetime
from agent_synth import AgentSynth

class DataInspectorUI:
    def __init__(self):
        self.agent = AgentSynth()
        self.setup_session_state()

    def setup_session_state(self):
        """Initialize session state variables"""
        if 'current_data' not in st.session_state:
            st.session_state.current_data = None
        if 'feedback_count' not in st.session_state:
            st.session_state.feedback_count = 0
        if 'reference_data' not in st.session_state:
            st.session_state.reference_data = None

    def render_sidebar(self):
        """Render sidebar controls"""
        with st.sidebar:
            st.title('Data Generation Controls')

            # Data generation parameters
            data_size = st.number_input('Dataset Size', min_value=10, max_value=1000, value=100)
            
            # Scenario selection
            scenarios = self.agent.scenario_gen.list_scenarios()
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
                st.session_state.current_data = self.agent.generate_data(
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
                    self.agent.set_reference_data(reference_data)
                    st.session_state.reference_data = reference_data
                    st.success('Reference data loaded successfully!')
                except Exception as e:
                    st.error(f'Error loading reference data: {str(e)}')

            st.divider()

            # Export controls
            if st.session_state.current_data is not None:
                st.subheader('Export Data')
                export_path = st.text_input(
                    'Export filename',
                    value=f'synthetic_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
                )
                if st.button('Export Dataset'):
                    try:
                        export_path = Path(export_path)
                        self.agent.export_data(
                            st.session_state.current_data,
                            export_path
                        )
                        st.success(f'Data exported to {export_path}')
                    except Exception as e:
                        st.error(f'Error exporting data: {str(e)}')

    def render_data_view(self):
        """Render main data view and feedback interface"""
        st.title('Data Inspector')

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
        col1, col2 = st.columns(2)
        with col1:
            if st.button('👍 Like', use_container_width=True):
                self.agent.process_feedback(
                    f'batch_{st.session_state.feedback_count}',
                    'positive'
                )
                st.session_state.feedback_count += 1
                st.success('Positive feedback recorded!')

        with col2:
            if st.button('👎 Dislike', use_container_width=True):
                comment = st.text_input('What could be improved?')
                self.agent.process_feedback(
                    f'batch_{st.session_state.feedback_count}',
                    'negative',
                    comment
                )
                st.session_state.feedback_count += 1
                st.error('Negative feedback recorded.')

        # Quality metrics
        st.subheader('Data Quality Metrics')
        quality_report = self.agent.get_quality_report(st.session_state.current_data)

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
            title='Quality Scores by Field',
            color='Score',
            color_continuous_scale='RdYlGn'
        )
        st.plotly_chart(fig, use_container_width=True)

        # Recommendations
        if quality_report['recommendations']:
            st.subheader('Recommendations')
            for rec in quality_report['recommendations']:
                st.info(rec)

        # Distribution comparisons
        if st.session_state.reference_data is not None:
            st.subheader('Distribution Comparisons')
            for col in st.session_state.current_data.columns:
                if col in st.session_state.reference_data.columns:
                    fig = self.plot_distribution_comparison(col)
                    st.plotly_chart(fig, use_container_width=True)

    def plot_distribution_comparison(self, column: str):
        """Create distribution comparison plot for a column"""
        if pd.api.types.is_numeric_dtype(st.session_state.current_data[column]):
            # Histogram for numerical data
            fig = px.histogram(
                title=f'Distribution Comparison - {column}',
                labels={'value': column, 'count': 'Frequency'}
            )
            fig.add_histogram(
                x=st.session_state.reference_data[column],
                name='Reference',
                opacity=0.7
            )
            fig.add_histogram(
                x=st.session_state.current_data[column],
                name='Synthetic',
                opacity=0.7
            )
            fig.update_layout(barmode='overlay')
        else:
            # Bar chart for categorical data
            ref_counts = st.session_state.reference_data[column].value_counts(normalize=True)
            syn_counts = st.session_state.current_data[column].value_counts(normalize=True)

            categories = list(set(ref_counts.index) | set(syn_counts.index))
            ref_values = [ref_counts.get(cat, 0) for cat in categories]
            syn_values = [syn_counts.get(cat, 0) for cat in categories]

            fig = px.bar(
                x=categories,
                y=[ref_values, syn_values],
                title=f'Distribution Comparison - {column}',
                labels={'x': column, 'y': 'Proportion'},
                barmode='group'
            )
            fig.data[0].name = 'Reference'
            fig.data[1].name = 'Synthetic'

        return fig

    def run(self):
        """Run the Streamlit application"""
        st.set_page_config(
            page_title='AgentSynth Data Inspector',
            page_icon='🔍',
            layout='wide'
        )

        self.render_sidebar()
        self.render_data_view()

if __name__ == '__main__':
    app = DataInspectorUI()
    app.run()