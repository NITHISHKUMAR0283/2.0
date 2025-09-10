#!/usr/bin/env python3
"""
FloatChat Streamlit Demo with Real Groq AI Integration
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
import os
import asyncio
import time
from datetime import datetime

# Add the source directory to the Python path
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import our RAG pipeline
from simplified_rag_pipeline import SimpleRAGPipeline

# Configure Streamlit page
st.set_page_config(
    page_title="FloatChat - AI Oceanographic Assistant",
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
.success-box {
    background: linear-gradient(90deg, #e8f5e8 0%, #c8e6c8 100%);
    padding: 1rem;
    border-radius: 10px;
    margin: 1rem 0;
}
.error-box {
    background: linear-gradient(90deg, #ffebee 0%, #ffcdd2 100%);
    padding: 1rem;
    border-radius: 10px;
    margin: 1rem 0;
}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_database_stats():
    """Load database statistics."""
    try:
        # Try to find database
        db_paths = [
            "floatchat_indian_ocean_enhanced.db",
            os.path.join(os.getcwd(), "floatchat_indian_ocean_enhanced.db")
        ]
        
        db_path = None
        for path in db_paths:
            if os.path.exists(path):
                db_path = path
                break
        
        if not db_path:
            return {"error": "Database not found"}
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        stats = {}
        
        # Basic counts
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
        return {"error": str(e)}

@st.cache_resource
def get_rag_pipeline():
    """Initialize RAG pipeline."""
    api_key = st.secrets.get("GROQ_API_KEY", os.getenv('GROQ_API_KEY', ''))
    if not api_key:
        st.error("Please set GROQ_API_KEY in Streamlit secrets or environment variable")
        return None
    
    return SimpleRAGPipeline(api_key)

def run_async(coro):
    """Run async function in Streamlit."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()

def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<h1 class="main-header">🌊 FloatChat - AI Oceanographic Assistant</h1>', unsafe_allow_html=True)
    st.markdown("**Smart India Hackathon 2025 - Real AI-Powered Oceanographic Analysis with Groq**")
    
    # Initialize RAG pipeline
    pipeline = get_rag_pipeline()
    if not pipeline:
        st.error("Failed to initialize AI pipeline. Please check your Groq API key.")
        return
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 System Status")
        
        # Test connection
        with st.spinner("Testing AI connection..."):
            try:
                connection_status = run_async(pipeline.test_connection())
                if connection_status:
                    st.success("✅ AI System Ready")
                    st.success("✅ Database Connected") 
                else:
                    st.error("❌ Connection Issues")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
        
        st.divider()
        
        # Database stats
        st.header("📊 Database Info")
        db_stats = load_database_stats()
        
        if 'error' not in db_stats:
            st.metric("Total Measurements", f"{db_stats.get('total_measurements', 0):,}")
            st.metric("Depth Coverage", f"0-{db_stats.get('max_depth', 0):.0f}m")
            st.metric("Temperature Records", f"{db_stats.get('temperature_count', 0):,}")
        else:
            st.error(f"Database Error: {db_stats['error']}")
        
        st.divider()
        st.header("🤖 AI Model")
        st.info("**Groq Llama-3.1-70B**\n- Free & Fast\n- Oceanographic Expert")
    
    # Main interface
    st.divider()
    
    # AI Chat Interface
    st.subheader("💬 Ask FloatChat about Oceanographic Data")
    
    # Initialize chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.chat_history:
            if message['type'] == 'user':
                st.chat_message("user").write(message['content'])
            else:
                with st.chat_message("assistant"):
                    st.write(message['content'])
                    
                    # Show technical details in expander
                    if 'details' in message:
                        with st.expander("🔍 Technical Details"):
                            details = message['details']
                            if details.get('sql_query'):
                                st.code(details['sql_query'], language='sql')
                            if details.get('database_results'):
                                st.write(f"Database returned {len(details['database_results'])} records")
                                if details['database_results']:
                                    st.json(details['database_results'][:3])  # Show first 3 records
                            st.write(f"Response time: {details.get('response_time', 0):.2f}s")
                            st.write(f"Confidence: {details.get('confidence', 0):.2f}")
    
    # Query input
    user_query = st.chat_input("Ask about oceanographic data (e.g., 'What is the average temperature in the database?')")
    
    if user_query:
        # Add user message to chat
        st.session_state.chat_history.append({
            'type': 'user',
            'content': user_query
        })
        
        # Process with AI
        with st.spinner("🧠 Analyzing with Groq AI..."):
            try:
                response = run_async(pipeline.process_query(user_query))
                
                # Add AI response to chat
                ai_message = {
                    'type': 'assistant',
                    'content': response.answer,
                    'details': {
                        'sql_query': response.sql_query,
                        'database_results': response.database_results,
                        'response_time': response.response_time,
                        'confidence': response.confidence
                    }
                }
                st.session_state.chat_history.append(ai_message)
                
                # Show success message
                st.success(f"✅ Response generated in {response.response_time:.2f}s")
                
            except Exception as e:
                error_message = {
                    'type': 'assistant', 
                    'content': f"I encountered an error: {str(e)}"
                }
                st.session_state.chat_history.append(error_message)
                st.error(f"❌ Error: {str(e)}")
        
        st.rerun()
    
    # Example queries
    st.subheader("💡 Example Queries")
    
    col1, col2, col3 = st.columns(3)
    
    example_queries = [
        "What is the average temperature in the database?",
        "Show me salinity measurements at different depths",
        "Find temperature data from the last 6 months",
        "What is the deepest measurement in our data?",
        "Compare temperature and salinity patterns",
        "Show me data quality statistics"
    ]
    
    for i, query in enumerate(example_queries):
        col = [col1, col2, col3][i % 3]
        
        with col:
            if st.button(f"📊 {query}", key=f"example_{i}"):
                # Add to chat and process
                st.session_state.chat_history.append({
                    'type': 'user',
                    'content': query
                })
                
                with st.spinner("🧠 Processing..."):
                    try:
                        response = run_async(pipeline.process_query(query))
                        st.session_state.chat_history.append({
                            'type': 'assistant',
                            'content': response.answer,
                            'details': {
                                'sql_query': response.sql_query,
                                'database_results': response.database_results,
                                'response_time': response.response_time,
                                'confidence': response.confidence
                            }
                        })
                    except Exception as e:
                        st.session_state.chat_history.append({
                            'type': 'assistant',
                            'content': f"Error processing query: {str(e)}"
                        })
                
                st.rerun()
    
    # Footer
    st.divider()
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("🌊 **FloatChat Features**\n- Real Groq AI integration\n- Natural language queries\n- SQLite database analysis")
    
    with col2:
        st.success("⚡ **Performance**\n- Free Groq API\n- Sub-second responses\n- Real oceanographic data")
    
    with col3:
        st.warning("🏆 **SIH 2025 Ready**\n- Production system\n- Professional interface\n- AI-powered insights")

if __name__ == "__main__":
    main()