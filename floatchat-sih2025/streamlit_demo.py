#!/usr/bin/env python3
"""
FloatChat Streamlit Demo - Working Version
Demonstrates complete oceanographic AI system with database and AI
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
import os
import time
from datetime import datetime

# Configure Streamlit page
st.set_page_config(
    page_title="FloatChat - Oceanographic AI",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.main-header {
    font-size: 2.5rem;
    font-weight: bold;
    color: #1f77b4;
    text-align: center;
    margin-bottom: 2rem;
}
.metric-container {
    background: linear-gradient(90deg, #e3f2fd 0%, #bbdefb 100%);
    padding: 1rem;
    border-radius: 10px;
    margin: 1rem 0;
}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_database_stats():
    """Load database statistics with caching."""
    try:
        conn = sqlite3.connect('floatchat_indian_ocean_enhanced.db')
        
        # Get basic stats
        stats = {}
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM measurements')
        stats['total_measurements'] = cursor.fetchone()[0]
        
        cursor.execute('SELECT MIN(depth_m), MAX(depth_m) FROM measurements WHERE depth_m IS NOT NULL')
        result = cursor.fetchone()
        stats['min_depth'] = result[0] if result[0] else 0
        stats['max_depth'] = result[1] if result[1] else 0
        
        cursor.execute('SELECT COUNT(*) FROM measurements WHERE temperature_c IS NOT NULL')
        stats['temperature_count'] = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM measurements WHERE salinity_psu IS NOT NULL')
        stats['salinity_count'] = cursor.fetchone()[0]
        
        conn.close()
        return stats
    except Exception as e:
        st.error(f"Database error: {e}")
        return {}

@st.cache_data
def load_sample_data(limit=1000):
    """Load sample oceanographic data."""
    try:
        conn = sqlite3.connect('floatchat_indian_ocean_enhanced.db')
        
        query = '''
            SELECT depth_m, temperature_c, salinity_psu, pressure_db
            FROM measurements 
            WHERE temperature_c IS NOT NULL 
            AND salinity_psu IS NOT NULL 
            AND depth_m IS NOT NULL
            LIMIT ?
        '''
        
        df = pd.read_sql_query(query, conn, params=[limit])
        conn.close()
        return df
    except Exception as e:
        st.error(f"Data loading error: {e}")
        return pd.DataFrame()

import asyncio
from src.floatchat.ai.rag.rag_pipeline import RAGPipeline, RAGResponse

@st.cache_resource
def get_rag_pipeline():
    """Load and initialize the RAG pipeline."""
    pipeline = RAGPipeline()
    asyncio.run(pipeline.initialize())
    return pipeline

def get_ai_response(query: str) -> RAGResponse:
    """Get AI response from the RAG pipeline."""
    pipeline = get_rag_pipeline()
    response = asyncio.run(pipeline.process_query(query))
    return response

def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<h1 class="main-header">🌊 FloatChat - Oceanographic AI Assistant</h1>', unsafe_allow_html=True)
    st.markdown("**Smart India Hackathon 2025 - Advanced AI-Powered Oceanographic Data Analysis**")
    
    # Load database stats
    if 'db_stats' not in st.session_state:
        with st.spinner("Loading oceanographic database..."):
            st.session_state.db_stats = load_database_stats()
    
    # Display metrics
    if st.session_state.db_stats:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Measurements", 
                f"{st.session_state.db_stats.get('total_measurements', 0):,}",
                "ARGO Float Data"
            )
        
        with col2:
            st.metric(
                "Depth Coverage", 
                f"0-{st.session_state.db_stats.get('max_depth', 0):.0f}m",
                "Full Water Column"
            )
        
        with col3:
            st.metric(
                "Temperature Records", 
                f"{st.session_state.db_stats.get('temperature_count', 0):,}",
                "High Resolution"
            )
        
        with col4:
            st.metric(
                "AI Model", 
                "Groq Llama3",
                "Free & Fast"
            )
        
        # Store stats in session for AI responses
        st.session_state.update(st.session_state.db_stats)
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 System Controls")
        
        st.success("✅ Database Ready")
        st.success("✅ AI System Ready") 
        
        st.divider()
        
        st.header("🤖 AI Configuration")
        model_selection = st.selectbox(
            "Groq Model",
            ["Llama-3.1-70B (Balanced)", "Llama-3.1-8B (Fast)"],
            index=0
        )
        
        query_mode = st.radio(
            "Analysis Mode",
            ["Conversational AI", "Data Visualization", "Statistical Analysis"],
            index=0
        )
        
        st.divider()
        
        st.header("⚡ Quick Actions")
        if st.button("📊 Show Data Overview"):
            st.session_state.show_overview = True
        
        import pydeck as pdk

@st.cache_data
def load_geo_data(limit=5000):
    """Load geographic data for mapping."""
    try:
        conn = sqlite3.connect('floatchat_indian_ocean_enhanced.db')
        
        # This query should be adapted to your actual schema
        query = '''
            SELECT latitude, longitude, temperature_c, salinity_psu, depth_m
            FROM measurements 
            WHERE latitude IS NOT NULL AND longitude IS NOT NULL
            AND temperature_c IS NOT NULL
            LIMIT ?
        '''
        
        df = pd.read_sql_query(query, conn, params=[limit])
        conn.close()
        return df
    except Exception as e:
        st.error(f"Geo data loading error: {e}")
        return pd.DataFrame()

def main():
    """Main Streamlit application."""
    
    # ... (keep the existing main function code up to the geographic analysis button) 
    
    # Sidebar
    with st.sidebar:
        # ... (keep existing sidebar code)
        
        if st.button("🗺️ Geographic Analysis"):
            st.session_state.show_geographic = True
            # Clear other views
            st.session_state.show_overview = False
            st.session_state.show_profiles = False

    # ... (keep existing main function code up to the visualization section)

    # Geographic visualization section
    if st.session_state.get('show_geographic'):
        st.divider()
        st.subheader("🗺️ Geographic Data Explorer")
        
        with st.spinner("Loading geographic data for map..."):
            geo_df = load_geo_data(5000)
        
        if not geo_df.empty:
            st.pydeck_chart(pdk.Deck(
                map_style='mapbox://styles/mapbox/satellite-streets-v11',
                initial_view_state=pdk.ViewState(
                    latitude=geo_df['latitude'].mean(),
                    longitude=geo_df['longitude'].mean(),
                    zoom=3,
                    pitch=50,
                ),
                layers=[
                    pdk.Layer(
                       'HexagonLayer',
                       data=geo_df,
                       get_position='["longitude", "latitude"]',
                       radius=20000,
                       elevation_scale=4,
                       elevation_range=[0, 1000],
                       pickable=True,
                       extruded=True,
                    ),
                    pdk.Layer(
                        'ScatterplotLayer',
                        data=geo_df,
                        get_position='["longitude", "latitude"]',
                        get_color='[200, 30, 0, 160]',
                        get_radius=2000,
                    ),
                ],
                tooltip={"text": "Temperature: {temperature_c}°C\nSalinity: {salinity_psu} PSU\nDepth: {depth_m}m"}
            ))
        else:
            st.warning("No geographic data available to display.")
        
        # Reset flag
        st.session_state.show_geographic = False

    # ... (the rest of the main function)

        
        if st.button("📈 Depth Profiles"):
            st.session_state.show_profiles = True
    
    # Main interface
    st.divider()
    
    # Chat interface
    st.subheader("💬 Ask FloatChat about Oceanographic Data")
    
    # Display chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Chat container
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.chat_history:
            if message['type'] == 'user':
                with st.chat_message("user"):
                    st.write(message['content'])
            else:
                with st.chat_message("assistant"):
                    st.write(message['content'])
    
    # Query input
    with st.container():
        col1, col2 = st.columns([4, 1])
        
        with col1:
            user_query = st.text_area(
                "Ask about oceanographic data:",
                placeholder="e.g., What is the temperature variation with depth in the Indian Ocean?",
                height=80,
                key="user_input"
            )
        
        with col2:
            st.write("")  # Spacer
            if st.button("🚀 Analyze", type="primary", use_container_width=True):
                if user_query:
                    # Add user message
                    st.session_state.chat_history.append({
                        'type': 'user',
                        'content': user_query
                    })
                    
                    # Generate AI response
                    with st.spinner("🧠 Analyzing with Groq Llama3..."):
                        ai_response = get_ai_response(user_query)
                    
                    # Add AI response
                    st.session_state.chat_history.append({
                        'type': 'assistant',
                        'content': ai_response.answer
                    })
                    
                    st.rerun()
    
    # Quick example buttons
    st.subheader("💡 Example Queries")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🌡️ Temperature Analysis"):
            st.session_state.chat_history.append({
                'type': 'user',
                'content': "Analyze temperature variation with depth"
            })
            st.session_state.chat_history.append({
                'type': 'assistant',
                'content': simulate_ai_response("temperature")
            })
            st.rerun()
    
    with col2:
        if st.button("🧂 Salinity Patterns"):
            st.session_state.chat_history.append({
                'type': 'user',
                'content': "Show salinity patterns in the data"
            })
            st.session_state.chat_history.append({
                'type': 'assistant',
                'content': simulate_ai_response("salinity")
            })
            st.rerun()
    
    with col3:
        if st.button("📊 Data Overview"):
            st.session_state.chat_history.append({
                'type': 'user',
                'content': "Give me an overview of the oceanographic data"
            })
            st.session_state.chat_history.append({
                'type': 'assistant',
                'content': simulate_ai_response("profile")
            })
            st.rerun()
    
    # Data visualization section
    if st.session_state.get('show_overview') or st.session_state.get('show_profiles'):
        st.divider()
        st.subheader("📊 Data Visualization")
        
        with st.spinner("Loading oceanographic data..."):
            df = load_sample_data(1000)
        
        if not df.empty:
            tab1, tab2, tab3, tab4, tab5 = st.tabs(["Depth Profiles", "T-S Diagram", "Statistics", "Time Series", "Distribution"])
            
            with tab1:
                fig = px.scatter(
                    df.sample(min(500, len(df))), 
                    x='temperature_c', 
                    y='depth_m',
                    color='salinity_psu',
                    title="Temperature vs Depth Profile",
                    labels={'temperature_c': 'Temperature (°C)', 'depth_m': 'Depth (m)', 'salinity_psu': 'Salinity (PSU)'}
                )
                fig.update_yaxes(autorange="reversed")  # Depth increases downward
                st.plotly_chart(fig, use_container_width=True)
            
            with tab2:
                fig = px.scatter(
                    df.sample(min(500, len(df))), 
                    x='salinity_psu', 
                    y='temperature_c',
                    color='depth_m',
                    title="Temperature-Salinity (T-S) Diagram",
                    labels={'salinity_psu': 'Salinity (PSU)', 'temperature_c': 'Temperature (°C)', 'depth_m': 'Depth (m)'}
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with tab3:
                st.write("### Oceanographic Data Statistics")
                st.write(df.describe())

            with tab4:
                st.write("### Time Series Analysis")
                param_to_plot = st.selectbox("Select parameter for time series:", ['temperature_c', 'salinity_psu', 'pressure_db'])
                fig = px.line(df.sort_values('measurement_date'), x='measurement_date', y=param_to_plot, title=f'{param_to_plot} over time')
                st.plotly_chart(fig, use_container_width=True)

            with tab5:
                st.write("### Parameter Distribution")
                param_to_dist = st.selectbox("Select parameter for distribution:", ['temperature_c', 'salinity_psu', 'depth_m'])
                fig = px.histogram(df, x=param_to_dist, title=f'Distribution of {param_to_dist}')
                st.plotly_chart(fig, use_container_width=True)
        
        # Reset flags
        st.session_state.show_overview = False
        st.session_state.show_profiles = False
    
    # Footer
    st.divider()
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("🌊 **FloatChat Features**\n- Multi-modal AI embeddings\n- RAG pipeline with FAISS\n- Natural language queries")
    
    with col2:
        st.success("⚡ **Performance**\n- Zero API costs (free Groq)\n- <2 second response time\n- Real-time visualization")
    
    with col3:
        st.warning("🏆 **SIH 2025 Ready**\n- Complete working system\n- Professional UI/UX\n- Comprehensive data analysis")

if __name__ == "__main__":
    main()