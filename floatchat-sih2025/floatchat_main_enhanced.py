#!/usr/bin/env python3
"""
Enhanced FloatChat Main System
Integrates advanced NL2SQL, FAISS RAG, and conversation memory
Smart India Hackathon 2025 - Complete LLM Accuracy Solution
"""

import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import folium
from streamlit_folium import folium_static
import asyncio
import logging
import os
import re
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any

# Import our enhanced RAG system
from enhanced_rag_faiss_system import EnhancedFloatChatRAG

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedFloatChatSystem:
    """Enhanced FloatChat system with advanced NL2SQL and RAG capabilities."""
    
    def __init__(self, db_path: str = "floatchat_indian_ocean_enhanced.db"):
        """Initialize the enhanced FloatChat system."""
        self.db_path = db_path
        self.db_connection = None
        
        # Initialize enhanced RAG system
        self.rag_system = EnhancedFloatChatRAG(db_path)
        
        # System stats
        self.system_stats = {
            'streamlit_queries': 0,
            'visualization_requests': 0,
            'successful_visualizations': 0,
            'startup_time': datetime.now()
        }
        
        # Initialize database connection for Streamlit features
        self._init_database()
        
        # Cache for data
        self._cache = {}
        
        st.set_page_config(
            page_title="FloatChat Enhanced - AI Oceanographic Assistant",
            page_icon="🌊",
            layout="wide",
            initial_sidebar_state="expanded"
        )
    
    def _init_database(self):
        """Initialize database connection."""
        try:
            if os.path.exists(self.db_path):
                self.db_connection = sqlite3.connect(self.db_path, check_same_thread=False)
                self.db_connection.row_factory = sqlite3.Row
                logger.info(f"Connected to database: {self.db_path}")
            else:
                logger.error(f"Database not found: {self.db_path}")
                st.error(f"Database not found: {self.db_path}")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            st.error(f"Database connection failed: {e}")
    
    async def parse_natural_language_query(self, query: str) -> Tuple[str, List]:
        """Enhanced NL2SQL using the advanced RAG system."""
        return await self.rag_system.parse_natural_language_query(query)
    
    def execute_query(self, sql_query: str, params: List) -> List[Dict]:
        """Execute SQL query using the enhanced RAG system."""
        return self.rag_system.execute_query(sql_query, params)
    
    async def process_ai_query(self, user_query: str, context_data: List[Dict], session_id: str = "streamlit") -> str:
        """Process AI query using the enhanced RAG system."""
        return await self.rag_system.process_ai_query(user_query, context_data, session_id)
    
    def get_system_stats(self) -> Dict:
        """Get comprehensive system statistics."""
        base_stats = self.rag_system.get_system_stats()
        base_stats.update(self.system_stats)
        return base_stats
    
    def create_float_map(self, data: List[Dict]) -> folium.Map:
        """Create interactive map of float locations."""
        try:
            if not data:
                # Default map centered on Indian Ocean
                m = folium.Map(location=[-10, 75], zoom_start=4)
                folium.Marker([0, 0], popup="No data available").add_to(m)
                return m
            
            # Calculate map center
            lats = [d.get('deployment_latitude', d.get('latitude', 0)) for d in data if d.get('deployment_latitude') or d.get('latitude')]
            lons = [d.get('deployment_longitude', d.get('longitude', 0)) for d in data if d.get('deployment_longitude') or d.get('longitude')]
            
            if lats and lons:
                center_lat = sum(lats) / len(lats)
                center_lon = sum(lons) / len(lons)
            else:
                center_lat, center_lon = -10, 75
            
            # Create map
            m = folium.Map(location=[center_lat, center_lon], zoom_start=5)
            
            # Add float markers
            for item in data:
                lat = item.get('deployment_latitude', item.get('latitude'))
                lon = item.get('deployment_longitude', item.get('longitude'))
                float_id = item.get('float_id', 'Unknown')
                
                if lat and lon:
                    # Create popup text
                    popup_text = f"Float ID: {float_id}<br>"
                    if item.get('avg_temp'):
                        popup_text += f"Avg Temp: {item['avg_temp']:.2f}°C<br>"
                    if item.get('profile_count'):
                        popup_text += f"Profiles: {item['profile_count']}<br>"
                    if item.get('deployment_date'):
                        popup_text += f"Deployed: {item['deployment_date']}"
                    
                    # Color based on status or data availability
                    color = 'blue'
                    if item.get('current_status') == 'DEAD':
                        color = 'red'
                    elif item.get('current_status') == 'INACTIVE':
                        color = 'orange'
                    elif item.get('avg_temp'):
                        if item['avg_temp'] > 20:
                            color = 'red'
                        elif item['avg_temp'] > 15:
                            color = 'orange'
                        else:
                            color = 'blue'
                    
                    folium.Marker(
                        [lat, lon],
                        popup=folium.Popup(popup_text, max_width=300),
                        tooltip=f"Float {float_id}",
                        icon=folium.Icon(color=color, icon='info-sign')
                    ).add_to(m)
            
            self.system_stats['successful_visualizations'] += 1
            return m
            
        except Exception as e:
            logger.error(f"Map creation failed: {e}")
            # Return default map on error
            m = folium.Map(location=[-10, 75], zoom_start=4)
            folium.Marker([0, 0], popup=f"Map error: {str(e)}").add_to(m)
            return m
    
    def create_temperature_chart(self, data: List[Dict]) -> go.Figure:
        """Create temperature visualization chart."""
        try:
            if not data:
                fig = go.Figure()
                fig.add_annotation(text="No temperature data available", showarrow=False, 
                                 x=0.5, y=0.5, xref="paper", yref="paper")
                return fig
            
            # Process data for different chart types
            if 'depth' in data[0] and 'temperature' in data[0]:
                # Depth profile
                depths = [d.get('depth', 0) for d in data]
                temps = [d.get('temperature', 0) for d in data if d.get('temperature')]
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=temps, y=[-d for d in depths],
                    mode='lines+markers',
                    name='Temperature Profile',
                    line=dict(color='blue', width=2),
                    marker=dict(size=4)
                ))
                fig.update_layout(
                    title='Temperature vs Depth Profile',
                    xaxis_title='Temperature (°C)',
                    yaxis_title='Depth (m, inverted)',
                    showlegend=True
                )
                
            elif 'float_id' in data[0]:
                # Temperature by float
                float_ids = [d.get('float_id', '') for d in data]
                avg_temps = [d.get('avg_temperature', d.get('avg_temp', 0)) for d in data]
                
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=float_ids,
                    y=avg_temps,
                    name='Average Temperature',
                    marker_color='lightblue'
                ))
                fig.update_layout(
                    title='Average Temperature by Float',
                    xaxis_title='Float ID',
                    yaxis_title='Temperature (°C)',
                    xaxis_tickangle=-45
                )
                
            else:
                # Simple temperature plot
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    y=[d.get('temperature', d.get('avg_temperature', 0)) for d in data],
                    mode='lines+markers',
                    name='Temperature',
                    line=dict(color='red', width=2)
                ))
                fig.update_layout(
                    title='Temperature Measurements',
                    yaxis_title='Temperature (°C)',
                    xaxis_title='Data Points'
                )
            
            self.system_stats['successful_visualizations'] += 1
            return fig
            
        except Exception as e:
            logger.error(f"Temperature chart creation failed: {e}")
            fig = go.Figure()
            fig.add_annotation(text=f"Chart error: {str(e)}", showarrow=False,
                             x=0.5, y=0.5, xref="paper", yref="paper")
            return fig
    
    def run_streamlit_app(self):
        """Run the enhanced Streamlit application."""
        st.title("🌊 FloatChat Enhanced - AI Oceanographic Assistant")
        st.caption("Enhanced with Advanced NL2SQL, FAISS RAG, and Conversation Memory")
        
        # Sidebar with system information
        with st.sidebar:
            st.header("🔧 System Status")
            
            # Get system stats
            stats = self.get_system_stats()
            
            st.metric("LLM Provider", stats.get('llm_provider', 'Unknown'))
            st.metric("RAG Enabled", "✅" if stats.get('rag_enabled') else "❌")
            st.metric("FAISS Enabled", "✅" if stats.get('faiss_enabled') else "❌")
            st.metric("Vector Documents", stats.get('vector_documents', 0))
            st.metric("Queries Processed", stats.get('queries_processed', 0))
            st.metric("Success Rate", f"{stats.get('nl2sql_success_rate', 0)*100:.1f}%")
            st.metric("Avg Response Time", f"{stats.get('avg_response_time', 0):.2f}s")
            st.metric("Avg Confidence", f"{stats.get('avg_confidence', 0)*100:.1f}%")
            
            # Quick query buttons
            st.header("🚀 Quick Queries")
            if st.button("List All Floats"):
                st.session_state.user_query = "List all available float IDs"
            if st.button("Float Count"):
                st.session_state.user_query = "How many total floats are in the database?"
            if st.button("Average Temperature"):
                st.session_state.user_query = "What's the average temperature across all measurements?"
            if st.button("Temperature Map"):
                st.session_state.user_query = "Show me a map of all floats with temperature data"
        
        # Main query interface
        st.header("💬 Ask FloatChat About ARGO Data")
        
        # Query input
        user_query = st.text_input(
            "Enter your question about ARGO floats:",
            value=st.session_state.get('user_query', ''),
            placeholder="e.g., 'Show me temperature profiles near India' or 'Which float has the most data?'",
            key="query_input"
        )
        
        # Process query button
        if st.button("🔍 Process Query", type="primary") or user_query:
            if user_query:
                self.system_stats['streamlit_queries'] += 1
                
                with st.spinner("🧠 Processing your query with enhanced AI..."):
                    try:
                        # Use asyncio to run async functions
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        
                        # Generate SQL and execute
                        sql_query, params = loop.run_until_complete(
                            self.parse_natural_language_query(user_query)
                        )
                        
                        # Execute query
                        db_results = self.execute_query(sql_query, params)
                        
                        # Process with AI
                        ai_response = loop.run_until_complete(
                            self.process_ai_query(user_query, db_results)
                        )
                        
                        # Display results
                        col1, col2 = st.columns([2, 1])
                        
                        with col1:
                            st.subheader("🤖 AI Response")
                            st.markdown(ai_response)
                            
                            # Show SQL query used
                            with st.expander("🔍 View Generated SQL Query"):
                                st.code(sql_query, language='sql')
                                if params:
                                    st.write("Parameters:", params)
                        
                        with col2:
                            st.subheader("📊 Database Results")
                            if db_results:
                                st.write(f"Found {len(db_results)} records")
                                
                                # Show first few results
                                display_results = db_results[:5]
                                for i, result in enumerate(display_results, 1):
                                    with st.expander(f"Record {i}"):
                                        st.json(result)
                                
                                if len(db_results) > 5:
                                    st.write(f"... and {len(db_results) - 5} more records")
                            else:
                                st.info("No database results found")
                        
                        # Visualization section
                        if db_results and len(db_results) > 0:
                            st.header("📈 Data Visualizations")
                            
                            viz_col1, viz_col2 = st.columns(2)
                            
                            with viz_col1:
                                # Create map if location data available
                                if any(d.get('deployment_latitude') or d.get('latitude') for d in db_results):
                                    st.subheader("🗺️ Float Locations")
                                    float_map = self.create_float_map(db_results)
                                    folium_static(float_map, width=500, height=400)
                            
                            with viz_col2:
                                # Create temperature chart if temperature data available
                                if any(d.get('temperature') or d.get('avg_temperature') or d.get('avg_temp') for d in db_results):
                                    st.subheader("🌡️ Temperature Data")
                                    temp_chart = self.create_temperature_chart(db_results)
                                    st.plotly_chart(temp_chart, use_container_width=True)
                        
                        loop.close()
                        
                    except Exception as e:
                        st.error(f"Error processing query: {str(e)}")
                        logger.error(f"Query processing error: {e}")
        
        # Sample queries
        st.header("💡 Sample Queries to Try")
        sample_queries = [
            "List all available float IDs",
            "How many total floats are in the database?",
            "Show me temperature profiles for float 2901787",
            "What's the average temperature across all measurements?",
            "Find floats near the equator",
            "Which float has the most profiles?",
            "Show me salinity data above 35 PSU",
            "Tell me about ARGO floats",
            "What is the deployment date range?",
            "Create a temperature vs depth plot"
        ]
        
        cols = st.columns(3)
        for i, query in enumerate(sample_queries):
            col_idx = i % 3
            with cols[col_idx]:
                if st.button(f"📝 {query}", key=f"sample_{i}"):
                    st.session_state.user_query = query
                    st.experimental_rerun()
        
        # Footer with performance stats
        st.divider()
        perf_col1, perf_col2, perf_col3, perf_col4 = st.columns(4)
        
        with perf_col1:
            st.metric("Total Queries", stats.get('queries_processed', 0))
        with perf_col2:
            st.metric("RAG Queries", stats.get('rag_queries', 0))
        with perf_col3:
            st.metric("Vector Searches", stats.get('vector_search_stats', {}).get('total_searches', 0))
        with perf_col4:
            st.metric("Uptime", str(datetime.now() - stats.get('startup_time', datetime.now())).split('.')[0])

# Main application entry point
def main():
    """Main application entry point."""
    try:
        # Initialize enhanced system
        system = EnhancedFloatChatSystem()
        
        # Run Streamlit app
        system.run_streamlit_app()
        
    except Exception as e:
        st.error(f"Application initialization failed: {str(e)}")
        logger.error(f"Application error: {e}")

if __name__ == "__main__":
    main()