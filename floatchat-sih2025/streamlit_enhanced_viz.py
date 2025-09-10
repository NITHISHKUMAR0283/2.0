#!/usr/bin/env python3
"""
Enhanced FloatChat Streamlit Demo with Advanced Visualizations and Export Features
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
import os
import asyncio
import time
import json
from datetime import datetime
import io

# Add the source directory to the Python path
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import our components
from simplified_rag_pipeline import SimpleRAGPipeline
from visualization_tools import OceanographicVisualizer, create_dashboard_charts

# Configure Streamlit page
st.set_page_config(
    page_title="FloatChat - Enhanced AI Oceanographic Assistant",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
.main-header {
    font-size: 2.5rem;
    font-weight: bold;
    color: #1f77b4;
    text-align: center;
    margin-bottom: 1rem;
}
.metric-container {
    background: linear-gradient(90deg, #f0f8ff 0%, #e6f3ff 100%);
    padding: 1rem;
    border-radius: 10px;
    margin: 0.5rem 0;
}
.export-section {
    background: linear-gradient(90deg, #f8f9fa 0%, #e9ecef 100%);
    padding: 1rem;
    border-radius: 10px;
    margin: 1rem 0;
}
.stDownloadButton > button {
    background-color: #28a745;
    color: white;
    border: none;
}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_rag_pipeline():
    """Initialize RAG pipeline."""
    api_key = st.secrets.get("GROQ_API_KEY", os.getenv('GROQ_API_KEY', ''))
    if not api_key:
        st.error("Please set GROQ_API_KEY in Streamlit secrets or environment variable")
        return None
    
    return SimpleRAGPipeline(api_key)

@st.cache_resource
def get_visualizer():
    """Initialize visualizer."""
    return OceanographicVisualizer()

def run_async(coro):
    """Run async function in Streamlit."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()

def main():
    """Enhanced main Streamlit application."""
    
    # Header
    st.markdown('<h1 class="main-header">🌊 FloatChat - Enhanced AI Oceanographic Assistant</h1>', unsafe_allow_html=True)
    st.markdown("**Smart India Hackathon 2025 - Advanced AI with Real-time Visualizations & Data Export**")
    
    # Initialize components
    pipeline = get_rag_pipeline()
    visualizer = get_visualizer()
    
    if not pipeline:
        st.error("Failed to initialize AI pipeline. Please check your Groq API key.")
        return
    
    # Main tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🤖 AI Chat", "📊 Data Visualizations", "📈 Analytics Dashboard", "💾 Data Export"])
    
    # Tab 1: AI Chat (Enhanced)
    with tab1:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("💬 AI-Powered Oceanographic Analysis")
            
            # Initialize chat history
            if 'chat_history' not in st.session_state:
                st.session_state.chat_history = []
            
            # Display chat messages
            chat_container = st.container()
            with chat_container:
                for message in st.session_state.chat_history:
                    if message['type'] == 'user':
                        st.chat_message("user").write(message['content'])
                    else:
                        with st.chat_message("assistant"):
                            st.write(message['content'])
                            
                            # Enhanced technical details
                            if 'details' in message:
                                with st.expander("🔍 Technical Analysis Details"):
                                    details = message['details']
                                    
                                    col_a, col_b = st.columns(2)
                                    with col_a:
                                        st.metric("Response Time", f"{details.get('response_time', 0):.2f}s")
                                        st.metric("Confidence Score", f"{details.get('confidence', 0):.2f}")
                                    with col_b:
                                        st.metric("Database Records", len(details.get('database_results', [])))
                                        st.metric("Query Type", details.get('query_type', 'Unknown'))
                                    
                                    if details.get('sql_query'):
                                        st.code(details['sql_query'], language='sql')
                                    
                                    if details.get('database_results'):
                                        st.write("**Sample Data:**")
                                        if details['database_results']:
                                            sample_df = pd.DataFrame(details['database_results'][:5])
                                            st.dataframe(sample_df, use_container_width=True)
            
            # Enhanced query input
            user_query = st.chat_input("Ask about oceanographic data (e.g., 'Show temperature trends by depth')")
            
            if user_query:
                # Add user message
                st.session_state.chat_history.append({
                    'type': 'user',
                    'content': user_query
                })
                
                # Process with AI
                with st.spinner("🧠 Analyzing with Groq AI..."):
                    try:
                        start_time = time.time()
                        response = run_async(pipeline.process_query(user_query))
                        
                        # Enhanced AI response
                        ai_message = {
                            'type': 'assistant',
                            'content': response.answer,
                            'details': {
                                'sql_query': response.sql_query,
                                'database_results': response.database_results,
                                'response_time': response.response_time,
                                'confidence': response.confidence,
                                'query_type': 'Database Query'
                            }
                        }
                        st.session_state.chat_history.append(ai_message)
                        
                        # Success metrics
                        st.success(f"✅ Response generated in {response.response_time:.2f}s with {response.confidence:.1%} confidence")
                        
                    except Exception as e:
                        st.session_state.chat_history.append({
                            'type': 'assistant',
                            'content': f"I encountered an error: {str(e)}"
                        })
                        st.error(f"❌ Error: {str(e)}")
                
                st.rerun()
        
        with col2:
            st.subheader("🎯 Quick Actions")
            
            # Enhanced example queries with categories
            query_categories = {
                "📊 Data Overview": [
                    "What's the total number of measurements?",
                    "Show me database statistics",
                    "What's our data coverage?"
                ],
                "🌡️ Temperature Analysis": [
                    "Average temperature by depth",
                    "Temperature trends over time",
                    "Seasonal temperature patterns"
                ],
                "🌊 Spatial Analysis": [
                    "Measurements in Arabian Sea",
                    "Deepest recordings available",
                    "Regional data distribution"
                ],
                "🔬 Multi-Parameter": [
                    "Temperature-salinity relationship",
                    "Oxygen levels by depth",
                    "Parameter correlation analysis"
                ]
            }
            
            for category, queries in query_categories.items():
                st.markdown(f"**{category}**")
                for i, query in enumerate(queries):
                    if st.button(f"🔍 {query}", key=f"{category}_{i}"):
                        st.session_state.chat_history.append({
                            'type': 'user',
                            'content': query
                        })
                        st.rerun()
    
    # Tab 2: Data Visualizations
    with tab2:
        st.subheader("📊 Interactive Data Visualizations")
        
        # Visualization controls
        col1, col2, col3 = st.columns(3)
        
        with col1:
            viz_type = st.selectbox(
                "Choose Visualization:",
                ["Temperature vs Depth", "Spatial Distribution", "Time Series", "Depth Distribution", "Seasonal Analysis", "Correlation Matrix"]
            )
        
        with col2:
            data_limit = st.slider("Data Points", 500, 5000, 2000, 500)
        
        with col3:
            parameter = st.selectbox(
                "Parameter:",
                ["temperature_c", "salinity_psu", "pressure_db", "oxygen_ml_l"]
            )
        
        # Generate and display visualization
        try:
            with st.spinner(f"Generating {viz_type}..."):
                if viz_type == "Temperature vs Depth":
                    fig = visualizer.create_temperature_depth_profile(data_limit)
                elif viz_type == "Spatial Distribution":
                    fig = visualizer.create_spatial_distribution_map(data_limit)
                elif viz_type == "Time Series":
                    fig = visualizer.create_time_series_chart(parameter, data_limit)
                elif viz_type == "Depth Distribution":
                    fig = visualizer.create_depth_distribution_histogram()
                elif viz_type == "Seasonal Analysis":
                    fig = visualizer.create_seasonal_analysis(parameter)
                elif viz_type == "Correlation Matrix":
                    fig = visualizer.create_parameter_correlation_matrix()
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Download chart as HTML
                buffer = io.StringIO()
                fig.write_html(buffer, include_plotlyjs='cdn')
                html_data = buffer.getvalue()
                
                st.download_button(
                    label="📥 Download Chart as HTML",
                    data=html_data,
                    file_name=f"{viz_type.lower().replace(' ', '_')}.html",
                    mime="text/html"
                )
        
        except Exception as e:
            st.error(f"Visualization error: {e}")
    
    # Tab 3: Analytics Dashboard
    with tab3:
        st.subheader("📈 Comprehensive Analytics Dashboard")
        
        # Data summary
        with st.spinner("Loading analytics..."):
            summary = visualizer.get_data_summary()
        
        if 'error' not in summary:
            # Key metrics
            st.markdown("### 🔢 Key Metrics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Measurements", f"{summary.get('measurements_count', 0):,}")
            with col2:
                st.metric("Total Profiles", f"{summary.get('profiles_count', 0):,}")
            with col3:
                st.metric("Active Floats", f"{summary.get('floats_count', 0):,}")
            with col4:
                depth_range = summary.get('depth_range', {})
                max_depth = depth_range.get('max', 0)
                st.metric("Max Depth", f"{max_depth:,.0f}m")
            
            # Parameter availability
            st.markdown("### 🌡️ Parameter Availability")
            param_cols = st.columns(5)
            params_info = {
                'Temperature': 'temperature_c_available',
                'Salinity': 'salinity_psu_available',
                'Pressure': 'pressure_db_available',
                'Depth': 'depth_m_available',
                'Oxygen': 'oxygen_ml_l_available'
            }
            
            for i, (param_name, param_key) in enumerate(params_info.items()):
                with param_cols[i]:
                    value = summary.get(param_key, 0)
                    st.metric(param_name, f"{value:,}")
            
            # Coverage information
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 🗓️ Temporal Coverage")
                date_range = summary.get('date_range', {})
                if date_range.get('start') and date_range.get('end'):
                    st.info(f"**From:** {date_range['start']}\n\n**To:** {date_range['end']}")
                else:
                    st.warning("Date range information not available")
            
            with col2:
                st.markdown("### 🌍 Spatial Coverage")
                spatial = summary.get('spatial_coverage', {})
                if spatial.get('lat_range') and spatial.get('lon_range'):
                    lat_range = spatial['lat_range']
                    lon_range = spatial['lon_range']
                    st.info(f"**Latitude:** {lat_range[0]:.1f}° to {lat_range[1]:.1f}°\n\n**Longitude:** {lon_range[0]:.1f}° to {lon_range[1]:.1f}°")
                else:
                    st.warning("Spatial coverage information not available")
            
            # Multi-chart dashboard
            st.markdown("### 📊 Dashboard Overview")
            
            dashboard_charts = create_dashboard_charts(visualizer)
            
            # Display charts in organized layout
            if dashboard_charts:
                # Row 1: Temperature profile and spatial map
                col1, col2 = st.columns(2)
                with col1:
                    if 'temp_depth' in dashboard_charts:
                        st.plotly_chart(dashboard_charts['temp_depth'], use_container_width=True)
                with col2:
                    if 'spatial_map' in dashboard_charts:
                        st.plotly_chart(dashboard_charts['spatial_map'], use_container_width=True)
                
                # Row 2: Time series and seasonal analysis
                col1, col2 = st.columns(2)
                with col1:
                    if 'time_series' in dashboard_charts:
                        st.plotly_chart(dashboard_charts['time_series'], use_container_width=True)
                with col2:
                    if 'seasonal' in dashboard_charts:
                        st.plotly_chart(dashboard_charts['seasonal'], use_container_width=True)
                
                # Row 3: Depth distribution (full width)
                if 'depth_hist' in dashboard_charts:
                    st.plotly_chart(dashboard_charts['depth_hist'], use_container_width=True)
        
        else:
            st.error(f"Analytics error: {summary['error']}")
    
    # Tab 4: Data Export
    with tab4:
        st.subheader("💾 Data Export & Download")
        
        st.markdown("### 🔍 Custom Data Export")
        
        # Export controls
        col1, col2 = st.columns(2)
        
        with col1:
            export_type = st.selectbox(
                "Export Type:",
                ["Temperature Data", "Salinity Data", "Full Measurements", "Spatial Data", "Custom Query"]
            )
        
        with col2:
            export_format = st.selectbox("Format:", ["CSV", "JSON"])
        
        # Predefined queries
        export_queries = {
            "Temperature Data": """
                SELECT p.measurement_date, p.latitude, p.longitude, m.depth_m, m.temperature_c
                FROM measurements m
                JOIN profiles p ON m.profile_id = p.id
                WHERE m.temperature_c IS NOT NULL
                ORDER BY p.measurement_date DESC
                LIMIT 10000
            """,
            "Salinity Data": """
                SELECT p.measurement_date, p.latitude, p.longitude, m.depth_m, m.salinity_psu
                FROM measurements m
                JOIN profiles p ON m.profile_id = p.id
                WHERE m.salinity_psu IS NOT NULL
                ORDER BY p.measurement_date DESC
                LIMIT 10000
            """,
            "Full Measurements": """
                SELECT p.measurement_date, p.latitude, p.longitude, m.depth_m, 
                       m.temperature_c, m.salinity_psu, m.pressure_db, m.oxygen_ml_l
                FROM measurements m
                JOIN profiles p ON m.profile_id = p.id
                WHERE m.temperature_c IS NOT NULL OR m.salinity_psu IS NOT NULL
                ORDER BY p.measurement_date DESC
                LIMIT 5000
            """,
            "Spatial Data": """
                SELECT p.latitude, p.longitude, COUNT(m.id) as measurement_count,
                       AVG(m.temperature_c) as avg_temperature,
                       AVG(m.salinity_psu) as avg_salinity,
                       MAX(m.depth_m) as max_depth
                FROM profiles p
                JOIN measurements m ON p.id = m.profile_id
                WHERE p.latitude IS NOT NULL AND p.longitude IS NOT NULL
                GROUP BY p.latitude, p.longitude
            """
        }
        
        # Custom query option
        if export_type == "Custom Query":
            query = st.text_area("Enter SQL Query:", height=100)
        else:
            query = export_queries.get(export_type, "")
            st.code(query, language='sql')
        
        # Export button
        if st.button("📥 Generate Export"):
            if query.strip():
                with st.spinner("Preparing export..."):
                    try:
                        if export_format == "CSV":
                            export_data = visualizer.export_data_to_csv(query, f"{export_type}.csv")
                            mime_type = "text/csv"
                            file_ext = "csv"
                        else:
                            export_data = visualizer.export_data_to_json(query, f"{export_type}.json")
                            mime_type = "application/json"
                            file_ext = "json"
                        
                        if export_data and not export_data.startswith("No data") and not export_data.startswith("Export failed"):
                            # Show preview
                            st.success(f"Export generated! ({len(export_data)} characters)")
                            
                            # Download button
                            st.download_button(
                                label=f"📥 Download {export_type} as {export_format}",
                                data=export_data,
                                file_name=f"floatchat_{export_type.lower().replace(' ', '_')}.{file_ext}",
                                mime=mime_type
                            )
                            
                            # Show preview
                            with st.expander("📋 Preview Export Data"):
                                if export_format == "JSON":
                                    st.json(json.loads(export_data) if export_data.startswith('[') else export_data)
                                else:
                                    st.text(export_data[:1000] + "..." if len(export_data) > 1000 else export_data)
                        
                        else:
                            st.error(export_data)
                    
                    except Exception as e:
                        st.error(f"Export failed: {e}")
            else:
                st.warning("Please enter a SQL query")
    
    # Footer with system info
    st.divider()
    
    with st.expander("ℹ️ System Information"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.info("**🤖 AI Engine**\n- Groq Llama-3.1-70B\n- Free & Fast API\n- Oceanographic Expert")
        
        with col2:
            st.success("**📊 Features**\n- Real-time visualizations\n- Data export (CSV/JSON)\n- Interactive analytics")
        
        with col3:
            st.warning("**🏆 SIH 2025**\n- Production ready\n- Professional interface\n- Real AI integration")

if __name__ == "__main__":
    main()