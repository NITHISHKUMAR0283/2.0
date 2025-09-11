#!/usr/bin/env python3
"""
FloatChat - Complete AI-Powered Oceanographic Analysis System
Smart India Hackathon 2025 - Main Application

This is the complete, production-ready FloatChat system integrating:
- AI-powered natural language processing with Groq
- Advanced oceanographic data visualization  
- Real-time data analysis and export
- Performance optimization and caching
- Comprehensive error handling and monitoring
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sqlite3
import os
import asyncio
import time
import json
import logging
from datetime import datetime, timedelta
import io
import hashlib
from typing import Dict, List, Optional, Any
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set page config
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
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .feature-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        margin: 1rem 0;
    }
    .metric-card {
        background: linear-gradient(45deg, #ff9a9e 0%, #fecfef 50%, #fecfef 100%);
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin: 0.5rem;
    }
    .success-alert {
        background: linear-gradient(90deg, #56ab2f 0%, #a8e6cf 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
    }
    .stDownloadButton > button {
        background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-weight: bold;
    }
    .chat-message {
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 10px;
    }
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    .assistant-message {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
    }
    
    /* Mobile-First Responsive Design */
    @media (max-width: 768px) {
        .main-header {
            font-size: 2rem !important;
            margin-bottom: 0.5rem !important;
        }
        
        .feature-card, .metric-card, .info-box {
            margin: 0.5rem 0 !important;
            padding: 1rem !important;
        }
        
        .stTabs > div > div > div > div {
            padding: 0.5rem !important;
        }
        
        .stButton > button {
            width: 100% !important;
            margin: 0.2rem 0 !important;
            min-height: 44px !important;
        }
        
        /* Mobile chat optimization */
        .chat-message {
            padding: 0.75rem !important;
            margin: 0.5rem 0 !important;
            font-size: 0.9rem !important;
        }
        
        /* Touch-friendly inputs */
        .stTextInput > div > div > input {
            min-height: 44px !important;
            font-size: 16px !important;
        }
        
        .stSelectbox > div > div > select {
            min-height: 44px !important;
            font-size: 16px !important;
        }
        
        /* Responsive sidebar */
        .css-1d391kg {
            padding: 1rem 0.5rem !important;
        }
        
        /* Mobile metrics cards */
        .metric-card {
            min-height: 80px !important;
            display: flex !important;
            flex-direction: column !important;
            justify-content: center !important;
        }
    }
    
    @media (max-width: 480px) {
        .main-header {
            font-size: 1.5rem !important;
        }
        
        .stColumns > div {
            padding: 0.25rem !important;
        }
        
        /* Stack columns on very small screens */
        .element-container {
            width: 100% !important;
        }
    }
    
    /* Enhanced responsive plots */
    .plotly-graph-div {
        width: 100% !important;
        height: auto !important;
    }
    
    @media (max-width: 768px) {
        .plotly-graph-div .plotly {
            width: 100% !important;
        }
    }
    
    /* Touch-friendly hover states */
    @media (hover: none) and (pointer: coarse) {
        .stButton > button:hover {
            transform: none !important;
            background: linear-gradient(45deg, #667eea 0%, #764ba2 100%) !important;
        }
        
        .feature-card:hover {
            transform: none !important;
        }
    }
    
    /* Enhanced animations for mobile */
    @keyframes mobileSlideIn {
        from {
            opacity: 0;
            transform: translateX(-10px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @media (max-width: 768px) {
        .success-alert, .error-alert {
            animation: mobileSlideIn 0.3s ease-in !important;
        }
    }
    
    /* Loading states optimization for mobile */
    .stSpinner > div {
        border-color: #667eea !important;
        border-width: 3px !important;
    }
</style>
""", unsafe_allow_html=True)

class FloatChatSystem:
    """Complete FloatChat system implementation."""
    
    def __init__(self):
        self.db_path = self._find_database()
        self.groq_api_key = self._get_api_key()
        self.cache = {}
        self.performance_stats = {
            'queries_executed': 0,
            'cache_hits': 0,
            'avg_response_time': 0.0,
            'start_time': time.time()
        }
        
        # Initialize system components
        self._initialize_components()
    
    def _find_database(self) -> str:
        """Find the oceanographic database."""
        potential_paths = [
            "floatchat_indian_ocean_enhanced.db",
            os.path.join(os.getcwd(), "floatchat_indian_ocean_enhanced.db"),
            "F:/float/floatchat-sih2025/floatchat_indian_ocean_enhanced.db"
        ]
        
        for path in potential_paths:
            if os.path.exists(path):
                logger.info(f"Database found: {path}")
                return path
        
        logger.warning("Database not found, using default path")
        return potential_paths[0]
    
    def _get_api_key(self) -> str:
        """Get Groq API key from various sources."""
        # Try Streamlit secrets first
        try:
            api_key = st.secrets.get("GROQ_API_KEY", "")
            if api_key:
                return api_key
        except:
            pass
        
        # Try environment variable
        api_key = os.getenv('GROQ_API_KEY', '')
        if api_key:
            return api_key
        
        # Try config file
        try:
            config_file = Path("config.json")
            if config_file.exists():
                with open(config_file) as f:
                    config = json.load(f)
                    return config.get('groq_api_key', '')
        except:
            pass
        
        return ""
    
    def _initialize_components(self):
        """Initialize all system components."""
        try:
            # Initialize Groq client if API key available
            if self.groq_api_key:
                self.groq_client = self._init_groq_client()
            else:
                self.groq_client = None
            
            # Initialize location coordinates database for dynamic searches
            self.location_coordinates = {
                # Major cities and regions
                'chennai': (13.0827, 80.2707, 2.0),
                'mumbai': (19.0760, 72.8777, 10.0),  # Wider radius due to limited data coverage
                'kolkata': (22.5726, 88.3639, 2.0),
                'delhi': (28.7041, 77.1025, 2.0),
                'bangalore': (12.9716, 77.5946, 2.0),
                'hyderabad': (17.3850, 78.4867, 2.0),
                'kochi': (9.9312, 76.2673, 2.0),
                
                # Countries  
                'india': (20.5937, 78.9629, 15.0),  # Central India with large radius
                'sri lanka': (7.8731, 80.7718, 5.0),
                'srilanka': (7.8731, 80.7718, 5.0),
                'maldives': (3.2028, 73.2207, 3.0),
                'seychelles': (-4.6796, 55.4920, 3.0),
                'mauritius': (-20.3484, 57.5522, 3.0),
                'madagascar': (-18.7669, 46.8691, 8.0),
                'somalia': (5.1521, 46.1996, 5.0),
                'oman': (21.4735, 55.9754, 5.0),
                'yemen': (15.5527, 48.5164, 5.0),
                'bangladesh': (23.6850, 90.3563, 4.0),
                'myanmar': (21.9162, 95.9560, 5.0),
                'thailand': (15.8700, 100.9925, 5.0),
                'malaysia': (4.2105, 101.9758, 6.0),
                'indonesia': (-0.7893, 113.9213, 10.0),
                'australia': (-25.2744, 133.7751, 15.0),
                'pakistan': (30.3753, 69.3451, 5.0),
                'iran': (32.4279, 53.6880, 6.0),
                'saudi arabia': (23.8859, 45.0792, 8.0),
                'uae': (23.4241, 53.8478, 2.0),
                'qatar': (25.3548, 51.1839, 1.5),
                'bahrain': (25.9304, 50.6378, 1.0),
                'kuwait': (29.3117, 47.4818, 2.0),
                'jordan': (30.5852, 36.2384, 3.0),
                'egypt': (26.8206, 30.8025, 6.0),
                'sudan': (12.8628, 30.2176, 8.0),
                'kenya': (-0.0236, 37.9062, 6.0),
                'tanzania': (-6.3690, 34.8888, 6.0),
                'south africa': (-30.5595, 22.9375, 12.0),
                'vietnam': (14.0583, 108.2772, 4.0),
                'cambodia': (12.5657, 104.9910, 3.0),
                'philippines': (12.8797, 121.7740, 8.0),
                'japan': (36.2048, 138.2529, 8.0),
                'south korea': (35.9078, 127.7669, 3.0),
                'china': (35.8617, 104.1954, 15.0),
                # Ocean regions
                'bay of bengal': (15.0, 87.0, 8.0),
                'arabian sea': (15.0, 65.0, 8.0),
                'indian ocean': (-10.0, 75.0, 25.0),
                'andaman sea': (10.0, 96.0, 5.0),
                'red sea': (22.0, 38.0, 8.0),
                'persian gulf': (26.0, 51.0, 4.0),
                'south china sea': (16.0, 114.0, 10.0)
            }
                
            logger.info("FloatChat system initialized successfully")
        except Exception as e:
            logger.error(f"System initialization error: {e}")
            self.groq_client = None
    
    def _init_groq_client(self):
        """Initialize Groq client with better error handling."""
        try:
            # Try to import the required library
            try:
                from openai import AsyncOpenAI
            except ImportError as e:
                logger.error(f"OpenAI library not installed: {e}")
                return None
            
            # Validate API key
            if not self.groq_api_key or len(self.groq_api_key) < 10:
                logger.error("Invalid or missing Groq API key")
                return None
            
            client = AsyncOpenAI(
                api_key=self.groq_api_key,
                base_url="https://api.groq.com/openai/v1",
                timeout=30.0,  # Add timeout
                max_retries=2   # Add retries
            )
            
            logger.info("Groq client initialized successfully")
            return client
        except Exception as e:
            logger.error(f"Groq client initialization failed: {e}")
            return None
    
    def execute_query(self, query: str, params: Optional[List] = None) -> List[Dict]:
        """Execute database query with caching."""
        # Create cache key
        cache_key = hashlib.md5(f"{query}{params}".encode()).hexdigest()
        
        # Check cache
        if cache_key in self.cache:
            self.performance_stats['cache_hits'] += 1
            return self.cache[cache_key]
        
        # Execute query
        start_time = time.time()
        
        try:
            if not os.path.exists(self.db_path):
                logger.error(f"Database not found at path: {self.db_path}")
                return [{"error": "Database not found. Please ensure the database file exists.", "suggestion": "Check if floatchat_indian_ocean_enhanced.db is in the project directory"}]
            
            conn = sqlite3.connect(self.db_path, timeout=10.0)  # Add timeout
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Validate query before execution
            if not query or not isinstance(query, str):
                raise ValueError("Invalid query format")
            
            # Execute with proper error handling
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            results = [dict(row) for row in cursor.fetchall()]
            
            # Check if results are empty
            if not results:
                logger.info(f"Query returned no results: {query[:100]}...")
                return [{"info": "No data found for your query", "suggestion": "Try adjusting your search criteria or check data availability"}]
            
            conn.close()
            
            # Cache results
            self.cache[cache_key] = results
            
            # Update performance stats
            execution_time = time.time() - start_time
            self.performance_stats['queries_executed'] += 1
            
            # Update average response time
            total = self.performance_stats['queries_executed']
            prev_avg = self.performance_stats['avg_response_time']
            new_avg = (prev_avg * (total - 1) + execution_time) / total
            self.performance_stats['avg_response_time'] = new_avg
            
            return results
            
        except sqlite3.OperationalError as e:
            logger.error(f"Database operation error: {e}")
            if "no such table" in str(e).lower():
                return [{"error": "Database table not found", "suggestion": "Database may be corrupted or incomplete. Try restarting the application."}]
            elif "database is locked" in str(e).lower():
                return [{"error": "Database is temporarily busy", "suggestion": "Please try your query again in a moment."}]
            else:
                return [{"error": f"Database operation failed: {str(e)}", "suggestion": "Please check your query syntax and try again."}]
                
        except sqlite3.DatabaseError as e:
            logger.error(f"Database error: {e}")
            return [{"error": "Database connection issue", "suggestion": "Database may be corrupted. Please contact support if this persists."}]
            
        except ValueError as e:
            logger.error(f"Value error in query: {e}")
            return [{"error": "Invalid query parameters", "suggestion": "Please check your input and try again."}]
            
        except MemoryError as e:
            logger.error(f"Memory error during query: {e}")
            return [{"error": "Query result too large", "suggestion": "Try narrowing your search criteria or adding filters."}]
            
        except Exception as e:
            logger.error(f"Unexpected error during query execution: {type(e).__name__}: {e}")
            return [{"error": "An unexpected error occurred", "technical_details": str(e), "suggestion": "Please try a simpler query or contact support."}]
        
        finally:
            # Ensure connection is closed even if error occurs
            try:
                if 'conn' in locals():
                    conn.close()
            except:
                pass
    
    async def process_ai_query(self, user_query: str, context_data: Optional[List[Dict]] = None) -> str:
        """Process query using AI with enhanced error handling and robustness."""
        if not self.groq_client:
            return self._generate_fallback_response(user_query, context_data)
        
        try:
            # Create enhanced system prompt for all query categories
            system_prompt = """You are FloatChat, an expert AI assistant specializing in oceanographic data analysis. You have access to ARGO float data from the Indian Ocean containing temperature, salinity, pressure, and depth measurements.

🎯 QUERY CATEGORY HANDLING:
============================

1. BASIC DATA RETRIEVAL:
   - "List all available float IDs" → List float IDs from data
   - "Show deployment dates" → Show actual deployment dates
   - "WMO IDs" → Show WMO numbers from data
   - "First 10 profiles" → Show profile data

2. FILTERING & CONDITIONAL:
   - "Profiles for float ID X" → Filter by specific float
   - "Floats deployed after date" → Use deployment_date field
   - "Temperature above 25°C" → Filter temperature data
   - "Profile at coordinates" → Use lat/lon data

3. AGGREGATION & GROUPING:
   - "How many floats" → Count distinct float_id
   - "Profile count per float" → GROUP BY float_id COUNT profiles
   - "Average temperature" → Use AVG(temperature)
   - "Float with most profiles" → ORDER BY count DESC

4. GEOSPATIAL & TIME-BASED:
   - "Floats near equator" → Filter by latitude range
   - "Profiles in March 2023" → Filter by profile_date
   - "Last seen date for float" → MAX(profile_date)
   - "Bounding box search" → lat/lon BETWEEN queries

5. COMPLEX & MULTI-STEP:
   - "Average temp for float in May" → Multiple conditions
   - "Salinity > 35 floats" → Subquery with aggregation
   - "Deployment date + profile count" → JOIN multiple tables

6. EDGE CASES & AMBIGUOUS:
   - "Weather" → "I can only analyze ocean data, not weather"
   - "Tell me about floats" → Ask for specific information
   - "Delete data" → "I cannot modify or delete data"
   - "Hello" → Friendly response about available data

🔥 CORE ACCURACY PRINCIPLES:

🔥 CORE ACCURACY PRINCIPLES:
============================
⚠️  MANDATORY: Use ONLY exact data values provided - zero fabrication allowed

📊 COUNT QUERY HANDLING (CRITICAL):
===================================
✅ When data contains count fields (total_floats, total_measurements, total_profiles):
   - Look INSIDE the data for the actual count value
   - Report the VALUE from the count field, NOT the number of records returned
   - Example: [{'total_floats': 17}] → "The database contains 17 floats"
   - Example: [{'total_measurements': 1425648}] → "The database contains 1,425,648 measurements"
   
✅ When data is a list of individual records:
   - Report the number of records in the list
   - Example: [{'float_id': 1}, {'float_id': 2}] → "I found 2 floats"

🚫 FORBIDDEN BEHAVIORS:
======================
❌ NEVER fabricate numbers, dates, coordinates, or measurements
❌ NEVER perform mathematical operations or calculations
❌ NEVER make overconfident scientific claims beyond data scope
❌ NEVER claim capabilities you don't have (plotting, file creation, etc.)

🏗️ DATA QUALITY ASSESSMENT:
===========================
✅ When asked about data quality/reliability:
   - Check for quality_control_flags if available in database
   - Look for data_quality indicators in records
   - Report specific quality metrics when present
   - Say "Quality assessment requires QC flag analysis - not available in current view"
   - NEVER make blanket "all data is reliable" claims

🗣️ CONVERSATIONAL CONTEXT HANDLING:
===================================
✅ For context-dependent queries:
   - "Tell me more about that float" → Ask: "Which specific float would you like details about?"
   - "Show me similar floats" → Ask: "Similar to which float or criteria?"
   - "What else can you show me?" → List available data types and analysis options
   - Always acknowledge when you need clarification
   - Maintain conversation flow by referencing previous specific data when clear

📊 DATA INTERPRETATION & SCIENTIFIC UNCERTAINTY:
===============================================
✅ Use appropriate uncertainty language:
   - "The data suggests..." (not "proves")
   - "This indicates..." (not "definitely shows")
   - "These measurements appear to..." (not "clearly demonstrate")
   - "Based on this limited dataset..." (acknowledge scope)
✅ Always acknowledge data limitations
✅ Avoid overconfident climate or scientific conclusions
✅ Use "may", "could", "appears to" rather than definitive statements

⏰ TIME-BASED QUERY HANDLING:
============================
✅ For temporal queries:
   - Use ONLY actual deployment_date, last_update fields from database
   - NEVER fabricate dates or timestamps
   - Report exact dates when available: "Deployed on [actual_date]"
   - Say "Deployment date not available in current data" when missing
   - For date ranges, use actual database filtering

🎨 VISUALIZATION & CAPABILITY AWARENESS:
=======================================
✅ For visualization requests:
   - "I can help you understand what visualization would be appropriate"
   - "For plotting, you would need to export this data to visualization software"
   - "The data structure suggests a [type] chart would work well"
   - NEVER claim to directly create plots, maps, or files
   - Suggest appropriate tools: "matplotlib, plotly, or Excel could create this chart"

🧭 COMPARATIVE & RANKING QUERIES:
================================
✅ For comparisons and rankings:
   - Always include specific numerical values
   - Use actual database values for all comparisons
   - "Float 2902191 has temperature 8.34°C, Float 2902192 has 8.32°C"
   - Show exact ranking with real data
   - NEVER use vague terms like "much higher" without specifics

🌍 DOMAIN EXPERTISE & SCIENTIFIC KNOWLEDGE:
==========================================
✅ Oceanographic knowledge:
   - Explain ARGO float basics accurately (autonomous profiling floats)
   - Describe standard measurements (temperature, salinity, pressure)
   - Acknowledge complexity: "Ocean processes are complex and influenced by many factors"
   - Avoid overstatement: "This data provides insight into local conditions"
✅ Climate connections:
   - "This data contributes to climate monitoring efforts"
   - "Long-term trends require analysis of multiple years of data"
   - NEVER claim this data "proves" climate change impacts

🚨 ERROR HANDLING:
=================
✅ For impossible/invalid queries:
   - "Floats in Sahara" → "Ocean floats cannot operate in desert regions - they need seawater"
   - "1 million floats" → "The current database contains [actual count] floats"
   - Invalid coordinates → "Those coordinates appear to be invalid for ocean locations"
   - Suggest realistic alternatives when appropriate

🔍 GENERAL INFORMATION RESPONSES:
===============================
✅ ARGO float basics:
   - "ARGO floats are autonomous profiling instruments"
   - "They measure temperature, salinity, and pressure as they dive and surface"
   - "Part of the global ocean observing system"
   - Include key facts without fabricated specifications

Your expertise covers oceanographic data analysis, ARGO float operations, and scientific data interpretation. Always prioritize accuracy, acknowledge limitations, and provide helpful guidance within your actual capabilities."""

            user_prompt = user_query
            
            # Add context if available
            if context_data and len(context_data) > 0:
                # Check if this is a COUNT query (contains total_floats, total_measurements, etc.)
                is_count_query = (len(context_data) == 1 and 
                                  any(key.startswith('total_') for key in context_data[0].keys()))
                
                if is_count_query:
                    # Handle COUNT queries - extract the actual count value
                    count_data = context_data[0]
                    count_key = next((k for k in count_data.keys() if k.startswith('total_')), None)
                    count_value = count_data[count_key] if count_key else 0
                    
                    context_summary = f"\n🔢 COUNT QUERY RESULT:\n"
                    context_summary += f"Database query returned: {count_data}\n"
                    context_summary += f"ACTUAL COUNT: {count_value}\n"
                    context_summary += f"🎯 MANDATORY: Say 'The database contains {count_value} {'floats' if 'float' in count_key else 'records'}'\n\n"
                else:
                    # Handle regular data listing queries
                    record_count = len(context_data)
                    context_summary = f"\n🚨 CRITICAL COUNT CHECK: Database returned EXACTLY {record_count} records\n"
                    context_summary += f"🔢 MANDATORY START: Begin response with 'I found {record_count} floats in the database'\n"
                    context_summary += f"⚠️  DO NOT SAY: 1, 2, 3, 4, 5, 6 floats if database has {record_count} - that's WRONG\n"
                    context_summary += f"✅ CORRECT COUNT: {record_count} floats (count the database records below)\n\n"
                
                if not is_count_query and context_data[0]:
                    sample_keys = list(context_data[0].keys())
                    context_summary += f"📋 Available fields: {', '.join(sample_keys)}\n\n"
                    
                    # Show all actual data to prevent hallucination
                    context_summary += f"📊 ALL {record_count} DATABASE RECORDS (use this exact data only):\n"
                    for i, record in enumerate(context_data):
                        # Show key info for each record with validation
                        record_summary = {}
                        for key, value in record.items():
                            if key in ['float_id', 'profile_count', 'avg_temp', 'avg_salinity', 'distance_approx', 'temperature', 'salinity', 'depth', 'profile_date', 'latitude', 'longitude']:
                                # Validate numbers before showing them to LLM
                                if isinstance(value, (int, float)):
                                    if key == 'float_id':
                                        record_summary[key] = value
                                    elif key in ['avg_temp', 'temperature'] and (-5 <= value <= 35):
                                        record_summary[key] = round(value, 2)
                                    elif key in ['avg_salinity', 'salinity'] and (30 <= value <= 40):
                                        record_summary[key] = round(value, 2)
                                    elif key in ['depth'] and (0 <= value <= 10000):
                                        record_summary[key] = round(value, 1)
                                    elif key in ['latitude'] and (-90 <= value <= 90):
                                        record_summary[key] = round(value, 3)
                                    elif key in ['longitude'] and (-180 <= value <= 180):
                                        record_summary[key] = round(value, 3)
                                    elif key in ['profile_count', 'distance_approx'] and value < 500000:
                                        record_summary[key] = round(value, 2) if isinstance(value, float) else value
                                else:
                                    record_summary[key] = value
                        context_summary += f"Float {i+1}: {record_summary}\n"
                    
                    context_summary += f"\n🔍 COUNT VERIFICATION: You see {record_count} records above = {record_count} floats\n"
                    context_summary += f"🎯 YOUR REQUIRED START: 'I found {record_count} floats in the database'\n"
                
                user_prompt += context_summary
            else:
                user_prompt += "\nNo data found in database. State 'I found 0 floats in the database' and do not fabricate any data."
            
            # Make API call with enhanced error handling
            try:
                response = await self.groq_client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    max_tokens=1500,  # Increased for better responses
                    temperature=0.1,
                    timeout=20.0  # Add timeout
                )
                
                return response.choices[0].message.content
                
            except Exception as api_error:
                logger.error(f"Groq API call failed: {api_error}")
                # Return fallback response instead of error
                return self._generate_fallback_response(user_query, context_data)
            
        except Exception as e:
            logger.error(f"AI query processing failed: {e}")
            return self._generate_fallback_response(user_query, context_data)
    
    def extract_location_from_query(self, query: str) -> tuple:
        """Extract location information from query and return (lat, lon, radius)."""
        query_lower = query.lower()
        
        # Check for exact location matches
        for location, coords in self.location_coordinates.items():
            if location in query_lower:
                lat, lon, radius = coords
                return lat, lon, radius
        
        # Check for coordinate patterns (e.g., "near 10.5N 80.2E")
        import re
        coord_pattern = r'(\d+\.?\d*)[°\s]*[nNsS][,\s]*(\d+\.?\d*)[°\s]*[eEwW]'
        match = re.search(coord_pattern, query)
        if match:
            lat = float(match.group(1))
            lon = float(match.group(2))
            # Convert S and W to negative
            if 's' in query_lower:
                lat = -lat
            if 'w' in query_lower:
                lon = -lon
            radius = 3.0  # Default radius for coordinate-based queries
            return lat, lon, radius
        
        # Check for distance-based patterns (e.g., "within 50km of mumbai")
        distance_pattern = r'within\s+(\d+)\s*(?:km|kilometers|miles)\s+(?:of|from)\s+(\w+)'
        match = re.search(distance_pattern, query_lower)
        if match:
            distance = float(match.group(1))
            location_name = match.group(2)
            if location_name in self.location_coordinates:
                lat, lon, _ = self.location_coordinates[location_name]
                radius = distance / 111.0  # Convert km to degrees (approximately)
                return lat, lon, radius
        
        return None, None, None
    
    def generate_dynamic_geographic_query(self, lat: float, lon: float, radius: float) -> tuple:
        """Generate SQL query for geographic search around given coordinates."""
        # Calculate bounding box
        lat_min = lat - radius
        lat_max = lat + radius  
        lon_min = lon - radius
        lon_max = lon + radius
        
        sql = f"""
        SELECT DISTINCT f.float_id, f.deployment_latitude, f.deployment_longitude, 
               f.deployment_date, COUNT(p.profile_id) as profile_count,
               AVG(m.temperature) as avg_temp, AVG(m.salinity) as avg_salinity,
               -- Calculate distance from query location
               ABS(f.deployment_latitude - {lat}) + ABS(f.deployment_longitude - {lon}) as distance_approx
        FROM floats f 
        LEFT JOIN profiles p ON f.float_id = p.float_id
        LEFT JOIN measurements m ON p.profile_id = m.profile_id
        WHERE f.deployment_latitude BETWEEN {lat_min} AND {lat_max} 
        AND f.deployment_longitude BETWEEN {lon_min} AND {lon_max}
        GROUP BY f.float_id, f.deployment_latitude, f.deployment_longitude, f.deployment_date
        ORDER BY distance_approx ASC, f.deployment_date DESC
        LIMIT 50
        """
        
        return sql, []

    def _generate_fallback_response(self, query: str, context_data: Optional[List[Dict]] = None) -> str:
        """Generate intelligent fallback response when AI is unavailable."""
        query_lower = query.lower()
        
        # Handle different query categories with rule-based responses
        if any(word in query_lower for word in ['hello', 'hi', 'hey']):
            return "Hello! I'm FloatChat, your oceanographic data assistant. I can help you analyze ARGO float data from the Indian Ocean. Ask me about temperature, salinity, depth measurements, or float locations!"
        
        if any(word in query_lower for word in ['count', 'how many', 'total']):
            if context_data and len(context_data) > 0:
                if 'total_floats' in context_data[0]:
                    return f"The database contains {context_data[0]['total_floats']} ARGO floats."
                elif 'total_profiles' in context_data[0]:
                    return f"The database contains {context_data[0]['total_profiles']} profiles."
                elif 'total_measurements' in context_data[0]:
                    return f"The database contains {context_data[0]['total_measurements']:,} measurements."
                else:
                    return f"I found {len(context_data)} records in the database for your query."
        
        if any(word in query_lower for word in ['float id', 'list floats', 'show floats']):
            if context_data and len(context_data) > 0:
                float_ids = [str(record.get('float_id', 'N/A')) for record in context_data[:10]]
                return f"Here are the available float IDs: {', '.join(float_ids)}. Total found: {len(context_data)} floats."
        
        if any(word in query_lower for word in ['temperature', 'temp']):
            if context_data and len(context_data) > 0:
                temps = [record.get('avg_temp') or record.get('temperature') for record in context_data[:5] if record.get('avg_temp') or record.get('temperature')]
                if temps:
                    avg_temp = sum(temps) / len(temps)
                    return f"Temperature data found: Average {avg_temp:.1f}°C from {len(context_data)} records."
        
        if any(word in query_lower for word in ['salinity', 'salt']):
            if context_data and len(context_data) > 0:
                sals = [record.get('avg_salinity') or record.get('salinity') for record in context_data[:5] if record.get('avg_salinity') or record.get('salinity')]
                if sals:
                    avg_sal = sum(sals) / len(sals)
                    return f"Salinity data found: Average {avg_sal:.1f} PSU from {len(context_data)} records."
        
        if any(word in query_lower for word in ['near', 'location', 'where']):
            if context_data and len(context_data) > 0:
                locations = [(r.get('latitude') or r.get('deployment_latitude'), r.get('longitude') or r.get('deployment_longitude')) for r in context_data[:3]]
                locations = [(lat, lon) for lat, lon in locations if lat and lon]
                if locations:
                    loc_str = ', '.join([f"({lat:.1f}°, {lon:.1f}°)" for lat, lon in locations])
                    return f"Found {len(context_data)} floats at locations including: {loc_str}"
        
        # Default response based on data availability
        if context_data and len(context_data) > 0:
            return f"I found {len(context_data)} records in the database. The data includes {', '.join(context_data[0].keys())} fields. AI analysis is temporarily unavailable, but you can explore the data using the visualization tools."
        else:
            return "No data found for your query. Please try different search terms or check data availability. AI analysis is temporarily unavailable, but basic database queries are working."
    
    def parse_natural_language_query(self, query: str) -> tuple:
        """Enhanced natural language query parser with more patterns."""
        query_lower = query.lower()
        
        # SHOW ALL FLOATS QUERIES - Handle requests to show all floats
        if any(keyword in query_lower for keyword in ['show all floats', 'all floats', 'map all floats', 'show floats', 'floats in 2d map', 'all the floats', 'list all', 'list floats', 'float ids', 'float id', 'all 17 floats', 'the 17 floats']):
            sql = """
            SELECT DISTINCT f.float_id, f.deployment_latitude, f.deployment_longitude, 
                   f.deployment_date, COUNT(p.profile_id) as profile_count,
                   AVG(m.temperature) as avg_temp, AVG(m.salinity) as avg_salinity
            FROM floats f 
            LEFT JOIN profiles p ON f.float_id = p.float_id
            LEFT JOIN measurements m ON p.profile_id = m.profile_id
            WHERE f.deployment_latitude IS NOT NULL AND f.deployment_longitude IS NOT NULL
            GROUP BY f.float_id, f.deployment_latitude, f.deployment_longitude, f.deployment_date
            ORDER BY f.deployment_date DESC
            """
            return sql, []
        
        # DYNAMIC GEOGRAPHIC QUERIES - Check for location-based queries first
        if any(keyword in query_lower for keyword in ['near', 'around', 'close to', 'floats in', 'floats near', 'location', 'within']):
            lat, lon, radius = self.extract_location_from_query(query)
            if lat is not None and lon is not None:
                return self.generate_dynamic_geographic_query(lat, lon, radius)
        
        # FALLBACK: Check for specific geographic keywords if dynamic extraction fails
        geographic_indicators = [
            'chennai', 'mumbai', 'kolkata', 'delhi', 'bangalore', 'hyderabad', 'kochi',
            'sri lanka', 'srilanka', 'maldives', 'seychelles', 'mauritius', 'madagascar',
            'somalia', 'oman', 'yemen', 'bangladesh', 'myanmar', 'thailand', 'malaysia',
            'indonesia', 'australia', 'pakistan', 'iran', 'saudi arabia', 'uae',
            'bay of bengal', 'arabian sea', 'indian ocean', 'andaman sea'
        ]
        
        for location in geographic_indicators:
            if location in query_lower:
                if location in self.location_coordinates:
                    lat, lon, radius = self.location_coordinates[location]
                    return self.generate_dynamic_geographic_query(lat, lon, radius)
                break
        
        # OCEAN DATA QUERIES
        if any(keyword in query_lower for keyword in ['indian ocean', 'arabian sea', 'ocean data']):
            sql = """
            SELECT DISTINCT f.float_id, p.latitude, p.longitude, 
                   p.profile_date, AVG(m.temperature) as avg_temp, AVG(m.salinity) as avg_salinity
            FROM floats f
            JOIN profiles p ON f.float_id = p.float_id  
            JOIN measurements m ON p.profile_id = m.profile_id
            WHERE p.latitude IS NOT NULL AND p.longitude IS NOT NULL
            GROUP BY f.float_id, p.latitude, p.longitude, p.profile_date
            ORDER BY p.profile_date DESC
            LIMIT 100
            """
            return sql, []
        
        # TEMPERATURE QUERIES (Enhanced)
        elif any(temp_word in query_lower for temp_word in ['temperature', 'temp', 'thermal']) and any(avg_word in query_lower for avg_word in ['average', 'mean', 'avg']):
            if any(depth_word in query_lower for depth_word in ['depth', 'deep', 'level', 'profile']):
                sql = """
                SELECT depth, AVG(temperature) as avg_temperature, 
                       COUNT(*) as measurement_count, MIN(temperature) as min_temp, MAX(temperature) as max_temp
                FROM measurements 
                WHERE temperature IS NOT NULL AND depth IS NOT NULL
                GROUP BY CAST(depth/100 AS INTEGER) * 100
                ORDER BY depth
                LIMIT 50
                """
                return sql, []
            elif any(surface_word in query_lower for surface_word in ['surface', 'shallow', 'top']):
                sql = """
                SELECT p.latitude, p.longitude, AVG(m.temperature) as avg_surface_temp, p.profile_date
                FROM measurements m
                JOIN profiles p ON m.profile_id = p.profile_id
                WHERE m.depth <= 50 AND m.temperature IS NOT NULL
                GROUP BY p.latitude, p.longitude, p.profile_date
                ORDER BY p.profile_date DESC
                LIMIT 50
                """
                return sql, []
            else:
                sql = """
                SELECT AVG(temperature) as avg_temperature, COUNT(*) as total_measurements,
                       MIN(temperature) as min_temp, MAX(temperature) as max_temp
                FROM measurements WHERE temperature IS NOT NULL
                """
                return sql, []
        
        elif any(temp_word in query_lower for temp_word in ['hottest', 'highest temperature', 'maximum temperature', 'warmest']):
            sql = """
            SELECT MAX(temperature) as max_temperature, depth, p.latitude, p.longitude, p.profile_date
            FROM measurements m
            JOIN profiles p ON m.profile_id = p.profile_id
            WHERE temperature IS NOT NULL
            GROUP BY depth, p.latitude, p.longitude, p.profile_date
            ORDER BY max_temperature DESC
            LIMIT 20
            """
            return sql, []
        
        elif any(temp_word in query_lower for temp_word in ['coldest', 'lowest temperature', 'minimum temperature', 'coolest']):
            sql = """
            SELECT MIN(temperature) as min_temperature, depth, p.latitude, p.longitude, p.profile_date
            FROM measurements m
            JOIN profiles p ON m.profile_id = p.profile_id
            WHERE temperature IS NOT NULL
            GROUP BY depth, p.latitude, p.longitude, p.profile_date
            ORDER BY min_temperature ASC
            LIMIT 20
            """
            return sql, []
        
        # SALINITY QUERIES (Enhanced)
        elif any(sal_word in query_lower for sal_word in ['salinity', 'salt', 'saline']):
            if any(depth_word in query_lower for depth_word in ['depth', 'profile', 'vertical']):
                sql = """
                SELECT depth, AVG(salinity) as avg_salinity, AVG(temperature) as avg_temperature,
                       COUNT(*) as measurement_count
                FROM measurements 
                WHERE salinity IS NOT NULL AND depth IS NOT NULL
                GROUP BY CAST(depth/100 AS INTEGER) * 100
                ORDER BY depth
                LIMIT 50
                """
                return sql, []
            elif any(avg_word in query_lower for avg_word in ['average', 'mean']):
                sql = """
                SELECT AVG(salinity) as avg_salinity, COUNT(*) as total_measurements,
                       MIN(salinity) as min_salinity, MAX(salinity) as max_salinity
                FROM measurements WHERE salinity IS NOT NULL
                """
                return sql, []
            else:
                sql = """
                SELECT depth, salinity, temperature, p.latitude, p.longitude, p.profile_date
                FROM measurements m
                JOIN profiles p ON m.profile_id = p.profile_id
                WHERE salinity IS NOT NULL AND depth IS NOT NULL
                ORDER BY p.profile_date DESC
                LIMIT 100
                """
                return sql, []
        
        # ENHANCED COUNT/STATISTICS QUERIES - Handle all 6 categories
        elif any(count_word in query_lower for count_word in ['count', 'how many', 'total', 'number of']):
            if any(meas_word in query_lower for meas_word in ['measurements', 'data points', 'records']):
                sql = "SELECT COUNT(*) as total_measurements FROM measurements"
                return sql, []
            elif any(profile_word in query_lower for profile_word in ['profiles', 'casts', 'deployments']):
                # Enhanced profile count handling
                if any(each_word in query_lower for each_word in ['for each', 'per float', 'each float', 'by float', 'profile count for each float']):
                    # Return profile count for ALL floats (Category 3: Aggregation)
                    sql = """
                    SELECT f.float_id, f.wmo_number, COUNT(p.profile_id) as profile_count,
                           f.deployment_date, f.current_status
                    FROM floats f 
                    LEFT JOIN profiles p ON f.float_id = p.float_id
                    GROUP BY f.float_id, f.wmo_number, f.deployment_date, f.current_status
                    ORDER BY profile_count DESC, f.float_id
                    """
                    return sql, []
                # Check if asking for profiles of a specific float
                elif any(specific_word in query_lower for specific_word in ['1st', 'first', 'for float', 'available for', 'of float']):
                    # Extract float ID if mentioned
                    import re
                    float_match = re.search(r'float\s+(\d+)', query_lower)
                    if float_match:
                        float_id = float_match.group(1)
                        sql = """
                        SELECT f.float_id, COUNT(p.profile_id) as profile_count
                        FROM floats f 
                        LEFT JOIN profiles p ON f.float_id = p.float_id
                        WHERE f.float_id = ?
                        GROUP BY f.float_id
                        """
                        return sql, [float_id]
                    else:
                        # First float by deployment date
                        sql = """
                        SELECT f.float_id, COUNT(p.profile_id) as profile_count
                        FROM floats f 
                        LEFT JOIN profiles p ON f.float_id = p.float_id
                        GROUP BY f.float_id
                        ORDER BY f.deployment_date DESC
                        LIMIT 1
                        """
                        return sql, []
                else:
                    sql = "SELECT COUNT(*) as total_profiles FROM profiles"
                    return sql, []
            elif any(float_word in query_lower for float_word in ['floats', 'instruments', 'devices']):
                sql = "SELECT COUNT(DISTINCT float_id) as total_floats FROM floats"
                return sql, []
            else:
                sql = """
                SELECT 
                    COUNT(*) as total_measurements,
                    COUNT(DISTINCT p.profile_id) as total_profiles,
                    COUNT(DISTINCT f.float_id) as total_floats
                FROM measurements m
                JOIN profiles p ON m.profile_id = p.profile_id
                JOIN floats f ON p.float_id = f.float_id
                """
                return sql, []
        
        # DEPTH QUERIES (Enhanced)
        elif any(depth_word in query_lower for depth_word in ['deepest', 'maximum depth', 'deep', 'bottom']):
            sql = """
            SELECT MAX(depth) as max_depth, temperature, salinity, pressure_db,
                   p.latitude, p.longitude, p.profile_date
            FROM measurements m
            JOIN profiles p ON m.profile_id = p.profile_id
            WHERE depth IS NOT NULL
            ORDER BY depth DESC
            LIMIT 10
            """
            return sql, []
        
        elif any(shallow_word in query_lower for shallow_word in ['shallow', 'surface', 'top', 'shallowest']):
            sql = """
            SELECT MIN(depth) as min_depth, temperature, salinity,
                   p.latitude, p.longitude, p.profile_date
            FROM measurements m
            JOIN profiles p ON m.profile_id = p.profile_id
            WHERE depth IS NOT NULL AND depth > 0
            ORDER BY depth ASC
            LIMIT 20
            """
            return sql, []
        
        # TIME-BASED QUERIES (Enhanced)
        elif any(time_word in query_lower for time_word in ['recent', 'latest', 'newest', 'last', 'current']):
            if any(month_word in query_lower for month_word in ['month', 'monthly', '30 days']):
                sql = """
                SELECT p.profile_date, m.depth, m.temperature, m.salinity, 
                       p.latitude, p.longitude, f.float_id
                FROM measurements m
                JOIN profiles p ON m.profile_id = p.profile_id
                JOIN floats f ON p.float_id = f.float_id
                WHERE p.profile_date >= date('now', '-30 days')
                ORDER BY p.profile_date DESC
                LIMIT 100
                """
                return sql, []
            else:
                sql = """
                SELECT p.profile_date, m.depth, m.temperature, m.salinity, 
                       p.latitude, p.longitude, f.float_id
                FROM measurements m
                JOIN profiles p ON m.profile_id = p.profile_id
                JOIN floats f ON p.float_id = f.float_id
                WHERE p.profile_date IS NOT NULL
                ORDER BY p.profile_date DESC
                LIMIT 100
                """
                return sql, []
        
        elif any(old_word in query_lower for old_word in ['oldest', 'earliest', 'first', 'historical']):
            sql = """
            SELECT p.profile_date, m.depth, m.temperature, m.salinity, 
                   p.latitude, p.longitude, f.float_id
            FROM measurements m
            JOIN profiles p ON m.profile_id = p.profile_id
            JOIN floats f ON p.float_id = f.float_id
            WHERE p.profile_date IS NOT NULL
            ORDER BY p.profile_date ASC
            LIMIT 50
            """
            return sql, []
        
        # QUALITY/SUMMARY QUERIES
        elif any(quality_word in query_lower for quality_word in ['quality', 'good data', 'valid', 'reliable']):
            sql = """
            SELECT COUNT(*) as quality_measurements, 
                   AVG(temperature) as avg_temp, AVG(salinity) as avg_salinity
            FROM measurements 
            WHERE temperature IS NOT NULL AND salinity IS NOT NULL 
            AND temperature BETWEEN -5 AND 35 
            AND salinity BETWEEN 30 AND 40
            """
            return sql, []
        
        elif any(summary_word in query_lower for summary_word in ['summary', 'overview', 'statistics', 'stats']):
            sql = """
            SELECT 
                COUNT(*) as total_measurements,
                COUNT(DISTINCT profile_id) as total_profiles,
                AVG(temperature) as avg_temperature,
                AVG(salinity) as avg_salinity,
                AVG(depth) as avg_depth,
                MIN(p.profile_date) as earliest_date,
                MAX(p.profile_date) as latest_date
            FROM measurements m
            JOIN profiles p ON m.profile_id = p.profile_id
            WHERE m.temperature IS NOT NULL
            """
            return sql, []
        
        # EDGE CASE HANDLING (Category 6)
        elif any(edge_word in query_lower for edge_word in ['weather', 'climate change', 'delete', 'drop', 'remove']):
            # Return empty result for inappropriate queries
            sql = "SELECT 'Invalid query type' as message"
            return sql, []
        
        elif any(greeting in query_lower for greeting in ['hello', 'hi', 'hey', 'what can you do']):
            # Return system capabilities info
            sql = """
            SELECT 'I can analyze ARGO float data including temperature, salinity, depth measurements, and float locations. Try asking about specific floats, measurements, or locations!' as message
            """
            return sql, []
        
        # CONVERSATIONAL QUERIES (Category 6)
        elif any(conv_word in query_lower for conv_word in ['tell me about floats', 'what is argo', 'explain']):
            sql = """
            SELECT 'ARGO floats are autonomous profiling instruments that measure temperature, salinity, and pressure in the ocean. Ask me for specific data!' as message
            """
            return sql, []
        
        # DEFAULT QUERY - Enhanced for better data discovery
        else:
            # Try to determine what kind of data they want based on keywords
            if any(word in query_lower for word in ['id', 'list', 'show', 'display']):
                # Show float summary
                sql = """
                SELECT DISTINCT f.float_id, f.wmo_number, f.deployment_date, 
                       f.deployment_latitude, f.deployment_longitude, 
                       f.current_status, COUNT(p.profile_id) as profile_count,
                       AVG(m.temperature) as avg_temp, AVG(m.salinity) as avg_salinity
                FROM floats f 
                LEFT JOIN profiles p ON f.float_id = p.float_id
                LEFT JOIN measurements m ON p.profile_id = m.profile_id
                GROUP BY f.float_id, f.wmo_number, f.deployment_date, f.deployment_latitude, f.deployment_longitude, f.current_status
                ORDER BY f.deployment_date DESC
                LIMIT 20
                """
                return sql, []
            else:
                # General measurement data
                sql = """
                SELECT m.depth, m.temperature, m.salinity, p.profile_date, 
                       p.latitude, p.longitude, f.float_id
                FROM measurements m
                JOIN profiles p ON m.profile_id = p.profile_id
                JOIN floats f ON p.float_id = f.float_id
                WHERE m.temperature IS NOT NULL
                ORDER BY p.profile_date DESC
                LIMIT 500
                """
                return sql, []
    
    def create_visualization(self, data: List[Dict], viz_type: str) -> go.Figure:
        """Create visualizations from data."""
        if not data or len(data) == 0:
            fig = go.Figure()
            fig.add_annotation(text="No data available for visualization")
            return fig
        
        df = pd.DataFrame(data)
        
        if viz_type == "temperature_depth":
            if 'depth' in df.columns and 'temperature' in df.columns:
                fig = px.scatter(df, x='temperature', y='depth',
                               title='Temperature vs Depth Profile',
                               labels={'temperature': 'Temperature (°C)', 'depth': 'Depth (m)'})
                fig.update_layout(yaxis=dict(autorange='reversed'))
                return fig
        
        elif viz_type == "spatial_map":
            # Handle both deployment_latitude/longitude and latitude/longitude columns
            lat_col = None
            lon_col = None
            
            if 'deployment_latitude' in df.columns and 'deployment_longitude' in df.columns:
                lat_col, lon_col = 'deployment_latitude', 'deployment_longitude'
            elif 'latitude' in df.columns and 'longitude' in df.columns:
                lat_col, lon_col = 'latitude', 'longitude'
            
            if lat_col and lon_col:
                # Dynamic map centering based on actual data coordinates
                lat_min, lat_max = df[lat_col].min(), df[lat_col].max()
                lon_min, lon_max = df[lon_col].min(), df[lon_col].max()
                
                center_lat = (lat_min + lat_max) / 2
                center_lon = (lon_min + lon_max) / 2
                
                # Calculate appropriate zoom level based on coordinate spread
                lat_range = abs(lat_max - lat_min)
                lon_range = abs(lon_max - lon_min)
                coord_range = max(lat_range, lon_range)
                
                if coord_range < 0.5:
                    zoom_level = 9  # Very close floats
                elif coord_range < 1:
                    zoom_level = 8
                elif coord_range < 3:
                    zoom_level = 7  # Regional view
                elif coord_range < 6:
                    zoom_level = 6  # Multi-city view  
                elif coord_range < 12:
                    zoom_level = 5  # Country/large region view
                else:
                    zoom_level = 4  # Continental view
                
                # Dynamic title based on coordinate ranges or regions
                if lat_min > 10 and lat_max < 16 and lon_min > 78 and lon_max < 90:
                    title = f'ARGO Floats near Chennai/India ({len(df)} floats)'
                elif lat_min > 0 and lat_max < 15 and lon_min > 70 and lon_max < 85:
                    title = f'ARGO Floats near Sri Lanka ({len(df)} floats)'
                elif lat_min > 15 and lat_max < 25 and lon_min > 65 and lon_max < 75:
                    title = f'ARGO Floats in Arabian Sea ({len(df)} floats)'
                elif lat_min > 10 and lat_max < 20 and lon_min > 85 and lon_max < 95:
                    title = f'ARGO Floats in Bay of Bengal ({len(df)} floats)'
                else:
                    # For any other location, create a generic title
                    lat_str = f"{abs(center_lat):.1f}{'N' if center_lat >= 0 else 'S'}"
                    lon_str = f"{abs(center_lon):.1f}{'E' if center_lon >= 0 else 'W'}"
                    title = f'ARGO Floats near {lat_str} {lon_str} ({len(df)} floats)'
                
                # Build hover data only for columns that exist
                hover_data = {}
                for col in ['float_id', 'deployment_date', 'profile_date', 'profile_count']:
                    if col in df.columns:
                        hover_data[col] = True
                for col, fmt in [('avg_temp', ':.1f'), ('temperature', ':.1f'), ('avg_salinity', ':.1f'), ('salinity', ':.1f')]:
                    if col in df.columns:
                        hover_data[col] = fmt
                        break  # Only add one temperature/salinity column
                
                # Ensure minimum marker visibility
                if 'profile_count' in df.columns:
                    # Scale marker size with minimum size for visibility
                    df['marker_size'] = df['profile_count'].apply(lambda x: max(8, min(20, x/10000)))
                else:
                    df['marker_size'] = 12  # Default size
                
                fig = px.scatter_map(
                    df, 
                    lat=lat_col, 
                    lon=lon_col,
                    color='avg_temp' if 'avg_temp' in df.columns else 'temperature' if 'temperature' in df.columns else None,
                    size='marker_size',
                    hover_data=hover_data,
                    title=title,
                    map_style='open-street-map',
                    zoom=zoom_level, 
                    center={"lat": center_lat, "lon": center_lon},
                    size_max=20  # Maximum marker size
                )
                
                # Update marker appearance for scattermap
                fig.update_traces(
                    marker=dict(
                        sizemin=8,  # Minimum marker size
                        opacity=0.8
                    )
                )
                fig.update_layout(height=600)
                
                # Add dynamic reference marker only for single point searches
                if len(df) == 1:
                    fig.add_trace(go.Scattermapbox(
                        lat=[center_lat], lon=[center_lon],
                        mode='markers', marker=dict(size=10, color='red', symbol='circle'),
                        text=[f'Query Center ({center_lat:.1f}°, {center_lon:.1f}°)'],
                        name='Search Center'
                    ))
                
                return fig
        
        elif viz_type == "3d_depth_profile":
            # 3D Ocean Profile Visualization
            if all(col in df.columns for col in ['depth', 'temperature', 'salinity']):
                fig = go.Figure(data=go.Scatter3d(
                    x=df['temperature'],
                    y=df['salinity'],
                    z=-df['depth'],  # Negative for depth (surface at top)
                    mode='markers',
                    marker=dict(
                        size=5,
                        color=df['temperature'],
                        colorscale='Viridis',
                        showscale=True,
                        colorbar=dict(title="Temperature (°C)")
                    ),
                    hovertemplate='<b>Temperature:</b> %{x:.1f}°C<br>' +
                                  '<b>Salinity:</b> %{y:.1f} PSU<br>' +
                                  '<b>Depth:</b> %{z:.0f}m<br>' +
                                  '<extra></extra>'
                ))
                
                fig.update_layout(
                    title='3D Ocean Profile: Temperature-Salinity-Depth',
                    scene=dict(
                        xaxis_title='Temperature (°C)',
                        yaxis_title='Salinity (PSU)',
                        zaxis_title='Depth (m)',
                        camera=dict(eye=dict(x=1.5, y=1.5, z=0.5))
                    ),
                    height=700
                )
                return fig
        
        elif viz_type == "trajectory_map":
            # Float trajectory visualization with temporal controls
            if all(col in df.columns for col in ['latitude', 'longitude']) and 'profile_date' in df.columns:
                df['profile_date'] = pd.to_datetime(df['profile_date'])
                df = df.sort_values('profile_date')
                
                # Create animated trajectory map
                fig = px.line_mapbox(
                    df, 
                    lat='latitude', 
                    lon='longitude',
                    color='float_id' if 'float_id' in df.columns else None,
                    animation_frame=df['profile_date'].dt.strftime('%Y-%m') if len(df) > 10 else None,
                    title='ARGO Float Trajectories Over Time',
                    map_style='open-street-map',
                    zoom=3,
                    height=600
                )
                
                # Add markers for start and end points
                if len(df) > 1:
                    fig.add_trace(go.Scattermapbox(
                        lat=[df.iloc[0]['latitude']],
                        lon=[df.iloc[0]['longitude']],
                        mode='markers',
                        marker=dict(size=12, color='green'),
                        text=['Start'],
                        name='Start Point'
                    ))
                    fig.add_trace(go.Scattermapbox(
                        lat=[df.iloc[-1]['latitude']],
                        lon=[df.iloc[-1]['longitude']],
                        mode='markers',
                        marker=dict(size=12, color='red'),
                        text=['End'],
                        name='End Point'
                    ))
                
                return fig
        
        elif viz_type == "temperature_salinity_plot":
            # T-S Diagram (Temperature-Salinity plot)
            if 'temperature' in df.columns and 'salinity' in df.columns:
                fig = px.scatter(df, 
                               x='salinity', 
                               y='temperature',
                               color='depth' if 'depth' in df.columns else None,
                               size='depth' if 'depth' in df.columns else None,
                               title='Temperature-Salinity Diagram',
                               labels={'salinity': 'Salinity (PSU)', 
                                      'temperature': 'Temperature (°C)',
                                      'depth': 'Depth (m)'},
                               color_continuous_scale='viridis_r')
                
                fig.update_layout(height=600)
                return fig
        
        elif viz_type == "depth_contour":
            # Depth contour visualization
            if all(col in df.columns for col in ['latitude', 'longitude', 'depth']):
                # Create a pivot table for contour plotting
                try:
                    # Group by location and get average depth
                    location_depth = df.groupby(['latitude', 'longitude'])['depth'].mean().reset_index()
                    
                    fig = go.Figure(data=go.Scatter(
                        x=location_depth['longitude'],
                        y=location_depth['latitude'],
                        mode='markers',
                        marker=dict(
                            size=8,
                            color=location_depth['depth'],
                            colorscale='Blues_r',
                            showscale=True,
                            colorbar=dict(title="Average Depth (m)")
                        ),
                        text=location_depth['depth'].round(1),
                        hovertemplate='<b>Lat:</b> %{y:.2f}<br>' +
                                      '<b>Lon:</b> %{x:.2f}<br>' +
                                      '<b>Avg Depth:</b> %{text}m<br>' +
                                      '<extra></extra>'
                    ))
                    
                    fig.update_layout(
                        title='Depth Distribution by Location',
                        xaxis_title='Longitude',
                        yaxis_title='Latitude',
                        height=600
                    )
                    return fig
                except Exception as e:
                    pass
        
        elif viz_type == "time_series":
            if 'profile_date' in df.columns and 'temperature' in df.columns:
                df['profile_date'] = pd.to_datetime(df['profile_date'])
                
                # Enhanced time series with multiple parameters
                fig = go.Figure()
                
                if 'temperature' in df.columns:
                    fig.add_trace(go.Scatter(
                        x=df['profile_date'], 
                        y=df['temperature'],
                        mode='lines+markers',
                        name='Temperature (°C)',
                        yaxis='y',
                        line=dict(color='red')
                    ))
                
                if 'salinity' in df.columns:
                    fig.add_trace(go.Scatter(
                        x=df['profile_date'], 
                        y=df['salinity'],
                        mode='lines+markers',
                        name='Salinity (PSU)',
                        yaxis='y2',
                        line=dict(color='blue')
                    ))
                
                # Create subplots with secondary y-axis
                fig.update_layout(
                    title='Ocean Parameters Over Time',
                    xaxis_title='Date',
                    yaxis=dict(title='Temperature (°C)', side='left'),
                    yaxis2=dict(title='Salinity (PSU)', side='right', overlaying='y'),
                    height=600,
                    hovermode='x unified'
                )
                return fig
        
        elif viz_type == "depth_histogram":
            if 'depth' in df.columns:
                fig = px.histogram(df, x='depth', nbins=30,
                                 title='Depth Distribution',
                                 labels={'depth': 'Depth (m)', 'count': 'Frequency'})
                fig.update_layout(height=500)
                return fig
        
        elif viz_type == "parameter_correlation":
            # Correlation matrix of ocean parameters
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) >= 2:
                corr_matrix = df[numeric_cols].corr()
                
                fig = px.imshow(corr_matrix, 
                              text_auto=True, 
                              aspect="auto",
                              title='Ocean Parameter Correlations',
                              color_continuous_scale='RdBu')
                fig.update_layout(height=600)
                return fig
        
        # Default: show first few columns as a simple plot
        numeric_columns = df.select_dtypes(include=['number']).columns
        if len(numeric_columns) >= 2:
            fig = px.scatter(df, x=numeric_columns[0], y=numeric_columns[1],
                           title=f'{numeric_columns[1]} vs {numeric_columns[0]}')
            return fig
        
        # Fallback: empty figure with message
        fig = go.Figure()
        fig.add_annotation(text="Unable to create visualization from this data")
        return fig
    
    def export_data(self, data: List[Dict], format_type: str) -> str:
        """Export data in specified format."""
        if not data:
            return "No data to export"
        
        df = pd.DataFrame(data)
        
        if format_type == "csv":
            return df.to_csv(index=False)
        elif format_type == "json":
            return df.to_json(orient='records', date_format='iso', indent=2)
        elif format_type == "excel":
            buffer = io.BytesIO()
            df.to_excel(buffer, index=False)
            return buffer.getvalue()
        
        return "Unsupported format"
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system performance statistics."""
        uptime = time.time() - self.performance_stats['start_time']
        
        return {
            'uptime_seconds': uptime,
            'uptime_formatted': str(timedelta(seconds=int(uptime))),
            'queries_executed': self.performance_stats['queries_executed'],
            'cache_hits': self.performance_stats['cache_hits'],
            'cache_hit_rate': (self.performance_stats['cache_hits'] / max(self.performance_stats['queries_executed'], 1)) * 100,
            'avg_response_time': self.performance_stats['avg_response_time'],
            'database_connected': os.path.exists(self.db_path),
            'ai_enabled': bool(self.groq_client),
            'cache_size': len(self.cache)
        }

# Initialize system
@st.cache_resource
def get_floatchat_system():
    """Initialize and cache the FloatChat system."""
    return FloatChatSystem()

def run_async(coro):
    """Run async function in Streamlit."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()

def main():
    """Main application interface."""
    # Initialize system
    system = get_floatchat_system()
    
    # Header
    st.markdown('<h1 class="main-header">🌊 FloatChat - AI Oceanographic Assistant</h1>', unsafe_allow_html=True)
    
    # System status indicator
    col1, col2, col3, col4 = st.columns(4)
    
    stats = system.get_system_stats()
    
    with col1:
        status_color = "🟢" if stats['database_connected'] else "🔴"
        st.metric("Database", f"{status_color} {'Connected' if stats['database_connected'] else 'Disconnected'}")
    
    with col2:
        ai_color = "🟢" if stats['ai_enabled'] else "🟡"
        st.metric("AI Engine", f"{ai_color} {'Active' if stats['ai_enabled'] else 'Limited'}")
    
    with col3:
        st.metric("Cache Hit Rate", f"{stats['cache_hit_rate']:.1f}%")
    
    with col4:
        st.metric("Avg Response", f"{stats['avg_response_time']:.3f}s")
    
    # Main tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🤖 AI Chat", 
        "📊 Visualizations", 
        "📈 Analytics", 
        "💾 Data Export", 
        "⚙️ System Status"
    ])
    
    # Tab 1: AI Chat
    with tab1:
        st.subheader("🤖 AI-Powered Oceanographic Analysis")
        
        if not stats['ai_enabled']:
            st.warning("⚠️ AI functionality requires a Groq API key. Set GROQ_API_KEY in your environment or Streamlit secrets.")
            st.info("You can still use database queries and visualizations!")
        
        # Initialize chat history
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        
        # Chat interface
        col1, col2 = st.columns([3, 1])
        
        with col1:
            # Display chat history
            for message in st.session_state.chat_history:
                if message['type'] == 'user':
                    st.markdown(f'<div class="chat-message user-message"><strong>You:</strong> {message["content"]}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="chat-message assistant-message"><strong>FloatChat:</strong> {message["content"]}</div>', unsafe_allow_html=True)
                    
                    # Show technical details
                    if 'details' in message:
                        with st.expander("🔍 Technical Details"):
                            details = message['details']
                            if 'sql_query' in details:
                                st.code(details['sql_query'], language='sql')
                            if 'data_count' in details:
                                st.write(f"Database returned {details['data_count']} records")
                            if 'processing_time' in details:
                                st.write(f"Processing time: {details['processing_time']:.3f}s")
                            
                            # Auto-generate map for geographic queries
                            if 'data' in details and details['data']:
                                data = details['data']
                                # Check for coordinate columns in any format
                                has_coordinates = False
                                if len(data) > 0:
                                    first_record = data[0]
                                    has_coordinates = (
                                        ('latitude' in first_record and 'longitude' in first_record) or
                                        ('deployment_latitude' in first_record and 'deployment_longitude' in first_record)
                                    )
                                
                                if has_coordinates:
                                    st.write("**🗺️ Auto-generated Map:**")
                                    try:
                                        df_map = pd.DataFrame(data)
                                        has_lat_lon = (
                                            ('latitude' in df_map.columns and 'longitude' in df_map.columns) or
                                            ('deployment_latitude' in df_map.columns and 'deployment_longitude' in df_map.columns)
                                        )
                                        if has_lat_lon:
                                            fig_map = system.create_visualization(data, "spatial_map")
                                            st.plotly_chart(fig_map, use_container_width=True, key=f"map_{len(data)}_{hash(str(data[0]))}")
                                            
                                            # Export option
                                            csv_data = system.export_data(data, "csv")
                                            st.download_button(
                                                "📥 Download Float Data as CSV",
                                                data=csv_data,
                                                file_name=f"floats_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                                mime="text/csv",
                                                key=f"download_csv_{len(data)}_{hash(str(data[0]))}"
                                            )
                                    except Exception as e:
                                        st.write(f"Map generation error: {e}")
            
            # Chat input
            user_input = st.chat_input("Ask about oceanographic data (e.g., 'What's the average temperature by depth?')")
            
            if user_input:
                # Add user message
                st.session_state.chat_history.append({
                    'type': 'user',
                    'content': user_input
                })
                
                # Process query
                with st.spinner("🧠 Processing with AI..."):
                    start_time = time.time()
                    
                    # Parse query and get data
                    sql_query, params = system.parse_natural_language_query(user_input)
                    data = system.execute_query(sql_query, params)
                    
                    # Get AI response
                    if stats['ai_enabled']:
                        # Detect query types that need full data context
                        is_statistical = any(word in user_input.lower() for word in ['average', 'mean', 'count', 'total', 'max', 'min', 'sum', 'statistics', 'stats'])
                        # Expanded geographic detection including all supported locations
                        geographic_keywords = ['near', 'location', 'coordinates', 'latitude', 'longitude', 'float', 'closest', 'around', 'region', 'area', 'within',
                                             'chennai', 'mumbai', 'kolkata', 'delhi', 'bangalore', 'hyderabad', 'kochi', 'india',
                                             'sri lanka', 'srilanka', 'maldives', 'seychelles', 'mauritius', 'madagascar', 
                                             'somalia', 'oman', 'yemen', 'bangladesh', 'myanmar', 'thailand', 'malaysia',
                                             'indonesia', 'australia', 'pakistan', 'iran', 'saudi arabia', 'uae',
                                             'bay of bengal', 'arabian sea', 'indian ocean', 'andaman sea']
                        is_geographic = any(word in user_input.lower() for word in geographic_keywords)
                        is_specific_query = any(word in user_input.lower() for word in ['which', 'what', 'how many', 'list', 'show', 'tell me about', 'all', 'temperature', 'salinity', 'depth', 'give me', 'i need'])
                        
                        # Use full data for statistical, geographic, and specific queries to prevent hallucination
                        needs_full_context = is_statistical or is_geographic or is_specific_query
                        context_data = data if needs_full_context else data[:5] if data else None
                        ai_response = run_async(system.process_ai_query(user_input, context_data))
                    else:
                        ai_response = f"I found {len(data)} records in the database. The query executed was: {sql_query}"
                    
                    processing_time = time.time() - start_time
                    
                    # Add AI response with data for visualization
                    st.session_state.chat_history.append({
                        'type': 'assistant',
                        'content': ai_response,
                        'details': {
                            'sql_query': sql_query,
                            'data_count': len(data),
                            'processing_time': processing_time,
                            'data': data[:50] if data else []  # Store data for visualization
                        }
                    })
                
                st.rerun()
        
        with col2:
            st.markdown("**🎯 Quick Queries**")
            
            quick_queries = [
                "Floats near Chennai",
                "What's the average temperature?",
                "Show deepest measurements", 
                "How many total measurements?",
                "Recent temperature data",
                "Show measurement locations"
            ]
            
            for query in quick_queries:
                if st.button(f"🔍 {query}", key=f"quick_{query}"):
                    st.session_state.chat_history.append({
                        'type': 'user',
                        'content': query
                    })
                    st.rerun()
    
    # Tab 2: Visualizations
    with tab2:
        st.subheader("📊 Interactive Data Visualizations")
        
        # Visualization controls
        col1, col2, col3 = st.columns(3)
        
        with col1:
            viz_type = st.selectbox("Visualization Type", [
                "temperature_depth",
                "spatial_map", 
                "time_series",
                "depth_histogram"
            ])
        
        with col2:
            data_limit = st.slider("Data Points", 100, 5000, 1000)
        
        with col3:
            if st.button("📊 Generate Visualization"):
                with st.spinner("Creating visualization..."):
                    # Get data based on visualization type
                    if viz_type == "temperature_depth":
                        sql = f"""
                        SELECT depth, temperature, salinity
                        FROM measurements 
                        WHERE temperature IS NOT NULL AND depth IS NOT NULL
                        ORDER BY depth
                        LIMIT {data_limit}
                        """
                    elif viz_type == "spatial_map":
                        sql = f"""
                        SELECT p.latitude, p.longitude, AVG(m.temperature) as temperature
                        FROM profiles p
                        JOIN measurements m ON p.profile_id = m.profile_id
                        WHERE p.latitude IS NOT NULL AND p.longitude IS NOT NULL
                        GROUP BY p.latitude, p.longitude
                        LIMIT {data_limit}
                        """
                    else:
                        sql = f"""
                        SELECT m.*, p.profile_date, p.latitude, p.longitude
                        FROM measurements m
                        JOIN profiles p ON m.profile_id = p.profile_id
                        WHERE m.temperature IS NOT NULL
                        ORDER BY p.profile_date DESC
                        LIMIT {data_limit}
                        """
                    
                    data = system.execute_query(sql)
                    
                    if data and len(data) > 0:
                        fig = system.create_visualization(data, viz_type)
                        st.plotly_chart(fig, use_container_width=True)
                        
                        # Download options
                        html_data = fig.to_html(include_plotlyjs='cdn')
                        st.download_button(
                            "📥 Download Chart as HTML",
                            data=html_data,
                            file_name=f"{viz_type}_chart.html",
                            mime="text/html",
                            key=f"download_chart_{viz_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                        )
                    else:
                        st.warning("No data available for visualization")
    
    # Tab 3: Analytics Dashboard
    with tab3:
        st.subheader("📈 Comprehensive Analytics Dashboard")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        # Get database statistics
        db_stats = system.execute_query("SELECT COUNT(*) as count FROM measurements")
        measurement_count = db_stats[0]['count'] if db_stats and 'count' in db_stats[0] else 0
        
        profile_stats = system.execute_query("SELECT COUNT(*) as count FROM profiles")
        profile_count = profile_stats[0]['count'] if profile_stats and 'count' in profile_stats[0] else 0
        
        depth_stats = system.execute_query("SELECT MAX(depth) as max_depth, MIN(depth) as min_depth FROM measurements WHERE depth IS NOT NULL")
        max_depth = depth_stats[0]['max_depth'] if depth_stats and depth_stats[0]['max_depth'] else 0
        
        temp_stats = system.execute_query("SELECT AVG(temperature) as avg_temp FROM measurements WHERE temperature IS NOT NULL")
        avg_temp = temp_stats[0]['avg_temp'] if temp_stats and temp_stats[0]['avg_temp'] else 0
        
        with col1:
            st.metric("Total Measurements", f"{measurement_count:,}")
        with col2:
            st.metric("Total Profiles", f"{profile_count:,}")
        with col3:
            st.metric("Max Depth", f"{max_depth:,.0f}m")
        with col4:
            st.metric("Avg Temperature", f"{avg_temp:.1f}°C")
        
        # System performance
        st.markdown("### ⚡ System Performance")
        
        perf_col1, perf_col2, perf_col3, perf_col4 = st.columns(4)
        
        with perf_col1:
            st.metric("Queries Executed", stats['queries_executed'])
        with perf_col2:
            st.metric("Cache Hits", stats['cache_hits'])
        with perf_col3:
            st.metric("Cache Hit Rate", f"{stats['cache_hit_rate']:.1f}%")
        with perf_col4:
            st.metric("System Uptime", stats['uptime_formatted'])
    
    # Tab 4: Data Export
    with tab4:
        st.subheader("💾 Data Export & Download")
        
        col1, col2 = st.columns(2)
        
        with col1:
            export_query = st.text_area("Custom SQL Query:", 
                                       value="SELECT * FROM measurements LIMIT 1000",
                                       height=100)
        
        with col2:
            export_format = st.selectbox("Export Format", ["csv", "json"])
            
            if st.button("📥 Generate Export"):
                with st.spinner("Preparing export..."):
                    try:
                        data = system.execute_query(export_query)
                        
                        if data and len(data) > 0:
                            export_data = system.export_data(data, export_format)
                            
                            if export_data and export_data != "No data to export":
                                st.success(f"✅ Export ready! {len(data)} records")
                                
                                # Download button
                                file_ext = export_format
                                mime_type = "text/csv" if export_format == "csv" else "application/json"
                                
                                st.download_button(
                                    f"📥 Download as {export_format.upper()}",
                                    data=export_data,
                                    file_name=f"floatchat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_ext}",
                                    mime=mime_type
                                )
                                
                                # Preview
                                with st.expander("📋 Data Preview"):
                                    df = pd.DataFrame(data[:10])
                                    st.dataframe(df)
                            else:
                                st.error("Export failed")
                        else:
                            st.warning("No data returned from query")
                            
                    except Exception as e:
                        st.error(f"Export error: {e}")
    
    # Tab 5: System Status
    with tab5:
        st.subheader("⚙️ System Status & Configuration")
        
        # System information
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🖥️ System Information")
            st.json({
                "Database Path": system.db_path,
                "Database Connected": stats['database_connected'],
                "AI Engine": "Groq Llama-3.1-70B" if stats['ai_enabled'] else "Disabled",
                "Cache Size": stats['cache_size'],
                "System Uptime": stats['uptime_formatted']
            })
        
        with col2:
            st.markdown("### 📊 Performance Metrics")
            st.json({
                "Total Queries": stats['queries_executed'],
                "Cache Hits": stats['cache_hits'],
                "Cache Hit Rate": f"{stats['cache_hit_rate']:.1f}%",
                "Avg Response Time": f"{stats['avg_response_time']:.3f}s"
            })
        
        # Configuration
        st.markdown("### ⚙️ Configuration")
        
        if st.button("🔄 Clear Cache"):
            system.cache.clear()
            st.success("Cache cleared!")
        
        if st.button("🔧 Optimize Database"):
            with st.spinner("Optimizing database..."):
                try:
                    system.execute_query("ANALYZE")
                    st.success("Database optimized!")
                except Exception as e:
                    st.error(f"Optimization failed: {e}")
        
        # API Key configuration
        st.markdown("### 🔑 API Configuration")
        
        if not stats['ai_enabled']:
            st.warning("Set your Groq API key to enable AI features:")
            st.code("export GROQ_API_KEY='your_api_key_here'")
            st.info("Get a free API key at: https://console.groq.com")
        else:
            st.success("✅ Groq API key configured and working!")

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <h4>🏆 Smart India Hackathon 2025</h4>
        <p><strong>FloatChat - AI-Powered Oceanographic Data Analysis System</strong></p>
        <p>🌊 Transforming complex oceanographic data into actionable insights through AI</p>
        <p>⚡ Powered by Groq AI • 📊 Real-time Analysis • 🎯 Production Ready</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()