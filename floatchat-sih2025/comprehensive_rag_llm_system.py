#!/usr/bin/env python3
"""
Comprehensive RAG-LLM System for FloatChat
Advanced implementation with FAISS, LLM integration, and oceanographic expertise
Handles both dead and active ARGO float databases
"""

import os
import sqlite3
import numpy as np
import pandas as pd
import faiss
import json
import pickle
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple, Optional
import logging
from dataclasses import dataclass
from sentence_transformers import SentenceTransformer
from groq import Groq
import re
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class QueryResult:
    """Structure for storing query results"""
    content: str
    metadata: Dict[str, Any]
    score: float
    source_type: str
    source_id: str
    db_type: str

class ComprehensiveRAGSystem:
    """
    Comprehensive RAG system for oceanographic data analysis
    Features:
    - Dual database support (active + dead floats)
    - Advanced FAISS vector search
    - LLM integration with Groq
    - Oceanographic domain expertise
    - Multi-modal embeddings
    """
    
    def __init__(self, groq_api_key: str = None):
        """Initialize the comprehensive RAG system"""
        self.dead_db_path = "floatchat_indian_ocean_enhanced.db"
        self.active_db_path = "floatchat_active_indian_ocean.db"
        self.vector_db_path = "comprehensive_oceanographic_vectors.faiss"
        self.metadata_path = "comprehensive_vector_metadata.pkl"
        
        # Initialize embedding model
        logger.info("🤖 Loading sentence transformer model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.embedding_dim = 384
        
        # Initialize FAISS components
        self.faiss_index = None
        self.vector_metadata = []
        
        # Initialize LLM client
        self.groq_client = None
        if groq_api_key:
            self.groq_client = Groq(api_key=groq_api_key)
            logger.info("✅ Groq LLM client initialized")
        else:
            logger.warning("⚠️ No Groq API key provided - using fallback responses")
        
        # Oceanographic domain knowledge
        self.oceanographic_knowledge = {
            'parameters': {
                'temperature': ['temp', 'thermal', 'heat', 'warm', 'cold', 'sst', 'celsius'],
                'salinity': ['salt', 'salinity', 'psu', 'conductivity', 'practical salinity'],
                'pressure': ['pressure', 'depth', 'dbar', 'decibar', 'depth profile'],
                'oxygen': ['oxygen', 'o2', 'dissolved oxygen', 'hypoxic', 'anoxic'],
                'density': ['density', 'sigma', 'potential density', 'buoyancy'],
                'chlorophyll': ['chlorophyll', 'chl', 'phytoplankton', 'biomass'],
                'ph': ['ph', 'acidity', 'alkalinity', 'hydrogen ion']
            },
            'regions': {
                'arabian_sea': ['arabian sea', 'arabian', 'western indian ocean'],
                'bay_of_bengal': ['bay of bengal', 'bengal', 'northeastern indian ocean'],
                'indian_ocean': ['indian ocean', 'indian', 'tropical indian ocean'],
                'equatorial': ['equatorial', 'equator', 'tropical zone'],
                'southern': ['southern indian ocean', 'southern', 'subtropical']
            },
            'processes': {
                'mixing': ['mixed layer', 'mld', 'mixing', 'convection', 'turbulence'],
                'stratification': ['thermocline', 'pycnocline', 'stratification', 'gradient'],
                'upwelling': ['upwelling', 'upwell', 'coastal upwelling'],
                'monsoon': ['monsoon', 'seasonal', 'sw monsoon', 'ne monsoon']
            },
            'water_masses': [
                'surface water', 'central water', 'intermediate water', 'deep water',
                'tropical surface water', 'indian ocean central water',
                'antarctic intermediate water', 'indian deep water'
            ]
        }
        
        # Query patterns for better understanding
        self.query_patterns = {
            'comparison': ['compare', 'difference', 'vs', 'versus', 'between', 'against'],
            'temporal': ['trend', 'change', 'over time', 'temporal', 'seasonal', 'annual'],
            'spatial': ['where', 'location', 'region', 'area', 'latitude', 'longitude'],
            'statistics': ['average', 'mean', 'maximum', 'minimum', 'range', 'statistics'],
            'educational': ['what is', 'how does', 'explain', 'why', 'definition']
        }
        
        logger.info("🌊 Comprehensive RAG System initialized successfully")
    
    def build_comprehensive_vector_database(self):
        """Build comprehensive vector database from both float databases"""
        logger.info("🏗️ Building comprehensive vector database...")
        
        all_texts = []
        all_metadata = []
        
        # Process both databases
        for db_path, db_type in [(self.dead_db_path, "dead"), (self.active_db_path, "active")]:
            if os.path.exists(db_path):
                texts, metadata = self._extract_comprehensive_texts(db_path, db_type)
                all_texts.extend(texts)
                all_metadata.extend(metadata)
                logger.info(f"✅ Processed {len(texts)} entries from {db_type} floats DB")
            else:
                logger.warning(f"⚠️ Database not found: {db_path}")
        
        if not all_texts:
            logger.error("❌ No data found in any database!")
            return False
        
        # Generate embeddings in batches
        logger.info(f"🧠 Generating embeddings for {len(all_texts)} text entries...")
        embeddings = self._generate_embeddings_batch(all_texts)
        
        # Build FAISS index
        logger.info("🔍 Building optimized FAISS index...")
        self._build_faiss_index(embeddings)
        
        # Store metadata
        self.vector_metadata = all_metadata
        
        # Save to disk
        self._save_vector_database()
        
        logger.info(f"""
🎉 Comprehensive Vector Database Built Successfully!
📊 Total Embeddings: {len(all_texts)}
🔍 FAISS Index Dimension: {self.embedding_dim}
💾 Vector DB: {self.vector_db_path}
📋 Metadata: {self.metadata_path}
        """)
        
        return True
    
    def _extract_comprehensive_texts(self, db_path: str, db_type: str) -> Tuple[List[str], List[Dict]]:
        """Extract comprehensive texts and metadata from database"""
        texts = []
        metadata = []
        
        conn = sqlite3.connect(db_path)
        
        try:
            # Define table names based on database type
            float_table = 'active_floats' if db_type == 'active' else 'floats'
            profile_table = 'active_profiles' if db_type == 'active' else 'profiles'
            measurement_table = 'active_measurements' if db_type == 'active' else 'measurements'
            
            # 1. Extract float-level information
            float_query = f"SELECT * FROM {float_table}"
            floats_df = pd.read_sql_query(float_query, conn)
            
            for _, float_row in floats_df.iterrows():
                text = self._create_comprehensive_float_text(float_row, db_type)
                texts.append(text)
                metadata.append({
                    'source_type': 'float',
                    'source_id': str(float_row['float_id']),
                    'db_type': db_type,
                    'float_id': str(float_row['float_id']),
                    'region': float_row.get('operating_region', 'Indian Ocean'),
                    'status': db_type.upper(),
                    'deployment_date': float_row.get('deployment_date'),
                    'location': {
                        'lat': float_row.get('deployment_latitude'),
                        'lon': float_row.get('deployment_longitude')
                    },
                    'total_profiles': float_row.get('total_profiles', 0)
                })
            
            # 2. Extract profile-level information (sample for performance)
            profile_query = f"""
            SELECT * FROM {profile_table} 
            WHERE profile_id IN (
                SELECT profile_id FROM {profile_table} 
                ORDER BY RANDOM() LIMIT 200
            )
            """
            profiles_df = pd.read_sql_query(profile_query, conn)
            
            for _, profile_row in profiles_df.iterrows():
                text = self._create_comprehensive_profile_text(profile_row, db_type)
                texts.append(text)
                metadata.append({
                    'source_type': 'profile',
                    'source_id': str(profile_row['profile_id']),
                    'db_type': db_type,
                    'float_id': str(profile_row['float_id']),
                    'cycle_number': profile_row['cycle_number'],
                    'date': profile_row['profile_date'],
                    'location': {
                        'lat': profile_row['latitude'],
                        'lon': profile_row['longitude']
                    },
                    'depth_range': {
                        'max': profile_row.get('max_depth', 2000)
                    }
                })
            
            # 3. Extract aggregated measurement statistics by depth layers
            depth_layers = [
                (0, 10, 'Surface Layer'),
                (10, 50, 'Mixed Layer'),
                (50, 200, 'Euphotic Zone'),
                (200, 500, 'Thermocline'),
                (500, 1000, 'Intermediate Water'),
                (1000, 2000, 'Deep Water')
            ]
            
            for min_depth, max_depth, layer_name in depth_layers:
                stats_query = f"""
                SELECT 
                    COUNT(*) as count,
                    AVG(temperature) as avg_temp, MIN(temperature) as min_temp, MAX(temperature) as max_temp,
                    AVG(salinity) as avg_sal, MIN(salinity) as min_sal, MAX(salinity) as max_sal,
                    AVG(pressure) as avg_pressure,
                    COUNT(DISTINCT profile_id) as profile_count
                FROM {measurement_table} 
                WHERE depth BETWEEN {min_depth} AND {max_depth}
                AND temperature IS NOT NULL AND salinity IS NOT NULL
                """
                
                stats_df = pd.read_sql_query(stats_query, conn)
                if not stats_df.empty and stats_df['count'].iloc[0] > 0:
                    row = stats_df.iloc[0]
                    text = self._create_depth_layer_text(row, min_depth, max_depth, layer_name, db_type)
                    texts.append(text)
                    metadata.append({
                        'source_type': 'depth_layer',
                        'source_id': f"{min_depth}-{max_depth}m",
                        'db_type': db_type,
                        'depth_range': {'min': min_depth, 'max': max_depth},
                        'layer_name': layer_name,
                        'measurement_count': int(row['count']),
                        'profile_count': int(row['profile_count']),
                        'parameters': ['temperature', 'salinity']
                    })
            
            # 4. Extract regional summaries
            if db_type == 'active':
                regions = ['Arabian Sea', 'Bay of Bengal', 'Central Indian Ocean', 
                          'Western Indian Ocean', 'Southern Indian Ocean']
                
                for region in regions:
                    region_query = f"""
                    SELECT 
                        COUNT(DISTINCT f.float_id) as float_count,
                        COUNT(DISTINCT p.profile_id) as profile_count,
                        COUNT(m.measurement_id) as measurement_count,
                        AVG(f.battery_voltage) as avg_battery,
                        AVG(f.transmission_success_rate) as avg_success_rate
                    FROM {float_table} f
                    LEFT JOIN {profile_table} p ON f.float_id = p.float_id
                    LEFT JOIN {measurement_table} m ON p.profile_id = m.profile_id
                    WHERE f.operating_region = ?
                    """
                    
                    region_df = pd.read_sql_query(region_query, conn, params=[region])
                    if not region_df.empty and region_df['float_count'].iloc[0] > 0:
                        row = region_df.iloc[0]
                        text = self._create_regional_summary_text(row, region, db_type)
                        texts.append(text)
                        metadata.append({
                            'source_type': 'regional_summary',
                            'source_id': region.replace(' ', '_').lower(),
                            'db_type': db_type,
                            'region': region,
                            'float_count': int(row['float_count']),
                            'profile_count': int(row['profile_count']),
                            'measurement_count': int(row['measurement_count'])
                        })
        
        except Exception as e:
            logger.error(f"Error extracting texts from {db_path}: {e}")
        
        finally:
            conn.close()
        
        return texts, metadata
    
    def _create_comprehensive_float_text(self, float_row: pd.Series, db_type: str) -> str:
        """Create comprehensive text description for a float"""
        status = "ACTIVE" if db_type == "active" else "DEAD"
        
        text = f"""ARGO Float {float_row['float_id']} - {status} oceanographic instrument
WMO Number: {float_row['wmo_number']}
Program: {float_row.get('program_name', 'INDIAN-OCEAN-ARGO')}
Platform Type: {float_row.get('platform_type', 'APEX')}
Current Status: {status} floating profiler

Deployment Information:
- Deployed on {float_row.get('deployment_date')} 
- Location: {float_row.get('deployment_latitude', 0):.3f}°N, {float_row.get('deployment_longitude', 0):.3f}°E
- Deployment depth: {float_row.get('deployment_depth', 0)}m

Operational Characteristics:
- Total profiles collected: {float_row.get('total_profiles', 0)}
- Quality-controlled profiles: {float_row.get('quality_profiles', 0)}
- Cycle time: {float_row.get('cycle_time_days', 10)} days
- Park pressure: {float_row.get('park_pressure_dbar', 1000)} dbar
- Profile pressure: {float_row.get('profile_pressure_dbar', 2000)} dbar"""
        
        if db_type == "active":
            text += f"""
Current Status (Active Float):
- Current position: {float_row.get('last_latitude', 0):.3f}°N, {float_row.get('last_longitude', 0):.3f}°E
- Last transmission: {float_row.get('last_transmission')}
- Battery voltage: {float_row.get('battery_voltage', 0):.1f}V
- Operating region: {float_row.get('operating_region', 'Indian Ocean')}
- Active for: {float_row.get('active_since_days', 0)} days
- Transmission success rate: {float_row.get('transmission_success_rate', 0)*100:.1f}%
- Data quality score: {float_row.get('data_quality_score', 0):.2f}"""
        
        text += f"""
Measurement Capabilities:
- Temperature profiles: Surface to {float_row.get('profile_pressure_dbar', 2000)}m depth
- Salinity measurements: Full water column profiling
- Pressure sensors: High precision depth measurements
- Additional sensors: May include dissolved oxygen, pH, chlorophyll-a
- Data transmission: Satellite communication system
- Quality control: Real-time and delayed mode processing"""
        
        return text.strip()
    
    def _create_comprehensive_profile_text(self, profile_row: pd.Series, db_type: str) -> str:
        """Create comprehensive text for an oceanographic profile"""
        status = "active" if db_type == "active" else "dead"
        
        text = f"""Oceanographic Profile from {status} ARGO Float {profile_row['float_id']}
Profile Details:
- Cycle number: {profile_row['cycle_number']}
- Date and time: {profile_row['profile_date']}
- Geographic location: {profile_row['latitude']:.3f}°N, {profile_row['longitude']:.3f}°E
- Profile direction: {profile_row.get('profile_direction', 'Ascending')}

Depth Coverage:
- Maximum depth: {profile_row.get('max_depth', 2000):.0f}m
- Measurement levels: {profile_row.get('num_levels', 100)} discrete depths
- Vertical sampling: {profile_row.get('vertical_sampling_scheme', 'Primary sampling')}

Data Quality:
- Data mode: {profile_row.get('data_mode', 'Real-time')} processing
- Quality flag: {profile_row.get('data_quality_flag', 1)} (1=good, 2=probably good, 3=probably bad, 4=bad)
- Processing date: {profile_row.get('processing_date', 'Not specified')}"""
        
        # Add oceanographic characteristics if available
        if profile_row.get('mixed_layer_depth'):
            text += f"\n- Mixed layer depth: {profile_row['mixed_layer_depth']:.1f}m"
        
        if profile_row.get('thermocline_depth'):
            text += f"\n- Thermocline depth: {profile_row['thermocline_depth']:.1f}m"
        
        if profile_row.get('water_mass_classification'):
            text += f"\n- Water mass: {profile_row['water_mass_classification']}"
        
        text += f"""
Measurements Available:
- Temperature vs depth profile
- Salinity vs depth profile  
- Pressure measurements
- Potential temperature calculations
- Density calculations
- Ocean basin: Indian Ocean region"""
        
        return text.strip()
    
    def _create_depth_layer_text(self, stats_row: pd.Series, min_depth: float, max_depth: float, layer_name: str, db_type: str) -> str:
        """Create text for depth layer statistics"""
        status = "active" if db_type == "active" else "dead"
        
        text = f"""Indian Ocean {layer_name} ({min_depth}-{max_depth}m) - {status} ARGO float data
Statistical Summary:
- Depth range: {min_depth}m to {max_depth}m
- Ocean layer: {layer_name}
- Total measurements: {int(stats_row['count'])} observations
- Profiles sampled: {int(stats_row['profile_count'])} vertical profiles

Temperature Characteristics:
- Average temperature: {stats_row['avg_temp']:.2f}°C
- Temperature range: {stats_row['min_temp']:.2f}°C to {stats_row['max_temp']:.2f}°C
- Temperature variability: {(stats_row['max_temp'] - stats_row['min_temp']):.2f}°C

Salinity Characteristics:
- Average salinity: {stats_row['avg_sal']:.2f} PSU
- Salinity range: {stats_row['min_sal']:.2f} to {stats_row['max_sal']:.2f} PSU
- Salinity variability: {(stats_row['max_sal'] - stats_row['min_sal']):.2f} PSU

Physical Properties:
- Average pressure: {stats_row['avg_pressure']:.1f} dbar
- Water column characteristics: {self._get_layer_characteristics(layer_name)}
- Oceanographic significance: {self._get_layer_significance(layer_name)}"""
        
        return text.strip()
    
    def _create_regional_summary_text(self, stats_row: pd.Series, region: str, db_type: str) -> str:
        """Create text for regional summary statistics"""
        text = f"""Active ARGO Float Network - {region}
Regional Operations Summary:
- Active floats deployed: {int(stats_row['float_count'])} instruments
- Total profiles collected: {int(stats_row['profile_count'])} vertical measurements
- Total measurements: {int(stats_row['measurement_count'])} data points

Fleet Health Status:
- Average battery voltage: {stats_row['avg_battery']:.1f}V
- Average transmission success: {stats_row['avg_success_rate']*100:.1f}%
- Operational reliability: {'Excellent' if stats_row['avg_success_rate'] > 0.9 else 'Good' if stats_row['avg_success_rate'] > 0.8 else 'Fair'}

Oceanographic Coverage:
- Region: {region} in Indian Ocean
- Monitoring focus: Temperature, salinity, and pressure profiles
- Depth coverage: Surface to 2000m
- Data applications: Climate monitoring, weather prediction, ocean research
- Real-time data availability: Continuous oceanographic observations"""
        
        return text.strip()
    
    def _get_layer_characteristics(self, layer_name: str) -> str:
        """Get characteristics for ocean layer"""
        characteristics = {
            'Surface Layer': 'Direct atmosphere-ocean interaction, diurnal heating',
            'Mixed Layer': 'Wind-driven mixing, homogeneous temperature and salinity',
            'Euphotic Zone': 'Light penetration, primary productivity, seasonal thermocline',
            'Thermocline': 'Rapid temperature decrease, density stratification',
            'Intermediate Water': 'Water mass mixing, nutrient-rich layers',
            'Deep Water': 'Cold, dense water masses, minimal temporal variability'
        }
        return characteristics.get(layer_name, 'Ocean water layer')
    
    def _get_layer_significance(self, layer_name: str) -> str:
        """Get oceanographic significance of layer"""
        significance = {
            'Surface Layer': 'Climate regulation, air-sea gas exchange',
            'Mixed Layer': 'Heat storage, carbon dioxide absorption',
            'Euphotic Zone': 'Marine ecosystem productivity, fisheries',
            'Thermocline': 'Water mass formation, circulation patterns',
            'Intermediate Water': 'Global circulation, nutrient transport',
            'Deep Water': 'Long-term climate memory, carbon storage'
        }
        return significance.get(layer_name, 'Ocean circulation and climate')
    
    def _generate_embeddings_batch(self, texts: List[str], batch_size: int = 100) -> np.ndarray:
        """Generate embeddings in batches for memory efficiency"""
        all_embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i + batch_size]
            batch_embeddings = self.embedding_model.encode(
                batch_texts, 
                convert_to_numpy=True,
                show_progress_bar=True if i == 0 else False
            )
            all_embeddings.append(batch_embeddings)
            
            if (i // batch_size + 1) % 10 == 0:
                logger.info(f"   Processed {i + len(batch_texts)}/{len(texts)} embeddings")
        
        return np.vstack(all_embeddings)
    
    def _build_faiss_index(self, embeddings: np.ndarray):
        """Build optimized FAISS index"""
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Use IndexFlatIP for exact cosine similarity search
        self.faiss_index = faiss.IndexFlatIP(self.embedding_dim)
        self.faiss_index.add(embeddings)
        
        logger.info(f"✅ FAISS index built with {embeddings.shape[0]} vectors")
    
    def _save_vector_database(self):
        """Save vector database and metadata to disk"""
        faiss.write_index(self.faiss_index, self.vector_db_path)
        
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(self.vector_metadata, f)
        
        logger.info("💾 Vector database saved to disk")
    
    def load_vector_database(self):
        """Load vector database from disk or create new one"""
        if os.path.exists(self.vector_db_path) and os.path.exists(self.metadata_path):
            logger.info("📚 Loading existing vector database...")
            
            self.faiss_index = faiss.read_index(self.vector_db_path)
            
            with open(self.metadata_path, 'rb') as f:
                self.vector_metadata = pickle.load(f)
            
            logger.info(f"✅ Loaded vector database with {len(self.vector_metadata)} entries")
        else:
            logger.warning("⚠️ Vector database not found. Building new one...")
            success = self.build_comprehensive_vector_database()
            if not success:
                logger.error("❌ Failed to build vector database")
                return False
        
        return True
    
    def intelligent_query(self, query: str, top_k: int = 15) -> List[QueryResult]:
        """Perform intelligent vector search with query enhancement"""
        if self.faiss_index is None:
            if not self.load_vector_database():
                return []
        
        # Enhance query with domain knowledge
        enhanced_query = self._enhance_query_with_domain_knowledge(query)
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([enhanced_query])
        faiss.normalize_L2(query_embedding)
        
        # Perform vector search
        scores, indices = self.faiss_index.search(query_embedding, top_k)
        
        # Process results
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.vector_metadata):
                metadata = self.vector_metadata[idx]
                
                # Get full content
                content = self._retrieve_full_content(metadata)
                
                results.append(QueryResult(
                    content=content,
                    metadata=metadata,
                    score=float(score),
                    source_type=metadata['source_type'],
                    source_id=str(metadata['source_id']),
                    db_type=metadata['db_type']
                ))
        
        # Re-rank results based on query type
        results = self._rerank_results(query, results)
        
        return results
    
    def _enhance_query_with_domain_knowledge(self, query: str) -> str:
        """Enhance query with oceanographic domain knowledge"""
        enhanced = query.lower()
        
        # Add parameter synonyms
        for category, terms in self.oceanographic_knowledge['parameters'].items():
            for term in terms:
                if term in enhanced and category not in enhanced:
                    enhanced += f" {category}"
        
        # Add regional context
        for region_key, terms in self.oceanographic_knowledge['regions'].items():
            for term in terms:
                if term in enhanced:
                    enhanced += " indian ocean oceanographic"
                    break
        
        # Add process context
        for process, terms in self.oceanographic_knowledge['processes'].items():
            for term in terms:
                if term in enhanced and process not in enhanced:
                    enhanced += f" {process}"
        
        # Add measurement context
        if any(param in enhanced for param in ['temperature', 'salinity', 'depth', 'profile']):
            enhanced += " argo float measurement oceanographic data profile"
        
        return enhanced
    
    def _retrieve_full_content(self, metadata: Dict) -> str:
        """Retrieve full content based on metadata"""
        # This would normally query the database for full content
        # For now, return a constructed response based on metadata
        source_type = metadata['source_type']
        
        if source_type == 'float':
            return f"ARGO Float {metadata['source_id']} ({metadata['db_type']} status) operating in {metadata['region']}"
        elif source_type == 'profile':
            return f"Oceanographic profile from float {metadata['float_id']}, cycle {metadata.get('cycle_number', 'unknown')}"
        elif source_type == 'depth_layer':
            return f"Depth layer analysis {metadata['source_id']} from {metadata['db_type']} floats"
        elif source_type == 'regional_summary':
            return f"Regional summary for {metadata['region']} with {metadata.get('float_count', 0)} active floats"
        else:
            return f"Oceanographic data from {source_type} {metadata['source_id']}"
    
    def _rerank_results(self, query: str, results: List[QueryResult]) -> List[QueryResult]:
        """Re-rank results based on query type and relevance"""
        query_lower = query.lower()
        
        # Boost relevant source types based on query
        if any(word in query_lower for word in ['active', 'current', 'operational']):
            # Boost active float results
            for result in results:
                if result.db_type == 'active':
                    result.score += 0.1
        
        if any(word in query_lower for word in ['region', 'area', 'ocean']):
            # Boost regional summaries
            for result in results:
                if result.source_type == 'regional_summary':
                    result.score += 0.1
        
        if any(word in query_lower for word in ['depth', 'layer', 'deep', 'surface']):
            # Boost depth layer results
            for result in results:
                if result.source_type == 'depth_layer':
                    result.score += 0.1
        
        # Sort by enhanced score
        results.sort(key=lambda x: x.score, reverse=True)
        
        return results
    
    def generate_comprehensive_response(self, query: str, context_results: List[QueryResult]) -> str:
        """Generate comprehensive response using LLM"""
        if not self.groq_client:
            return self._generate_smart_fallback_response(query, context_results)
        
        # Prepare context from top results
        context_pieces = []
        for i, result in enumerate(context_results[:5], 1):
            context_pieces.append(f"[Source {i} - {result.source_type} from {result.db_type} database - Score: {result.score:.3f}]\n{result.content}")
        
        context_text = "\n\n".join(context_pieces)
        
        # Create specialized prompt
        system_prompt = """You are an expert oceanographer and data scientist specializing in ARGO float data analysis. 
You have deep knowledge of ocean physics, marine instrumentation, and data interpretation.
Provide accurate, scientifically sound responses based on the ARGO float data provided."""
        
        user_prompt = f"""Based on the following ARGO float data from the Indian Ocean, please answer the user's question comprehensively and accurately.

OCEANOGRAPHIC DATA CONTEXT:
{context_text}

USER QUESTION: {query}

Instructions:
1. Provide a clear, scientific answer based on the data
2. Include specific measurements, locations, and dates when available
3. Explain oceanographic concepts for both experts and general users
4. If data is limited, clearly state what additional information would be helpful
5. Suggest relevant follow-up analyses or questions
6. Use proper oceanographic terminology
"""
        
        try:
            response = self.groq_client.chat.completions.create(
                model="llama3-70b-8192",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=1200
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            return self._generate_smart_fallback_response(query, context_results)
    
    def _generate_smart_fallback_response(self, query: str, context_results: List[QueryResult]) -> str:
        """Generate intelligent fallback response without LLM"""
        if not context_results:
            return f"""I couldn't find specific ARGO float data to answer: "{query}"

Suggestions:
- Try more specific terms like "temperature", "salinity", "Arabian Sea", or "Bay of Bengal"
- Ask about specific depth ranges (e.g., "surface temperature", "deep water salinity")
- Query about active vs dead floats ("active floats in Indian Ocean")
- Ask for comparisons ("compare temperature between regions")"""
        
        # Analyze results to generate smart response
        active_count = sum(1 for r in context_results if r.db_type == 'active')
        dead_count = sum(1 for r in context_results if r.db_type == 'dead')
        
        response = f"""Based on ARGO float data analysis for: "{query}"

Data Summary:
- Found {len(context_results)} relevant data sources
- Active floats: {active_count} sources
- Historical data: {dead_count} sources

Key Findings:"""
        
        for i, result in enumerate(context_results[:3], 1):
            preview = result.content[:200].replace('\n', ' ')
            response += f"\n{i}. {preview}... (Relevance: {result.score:.3f})"
        
        # Add insights based on source types
        source_types = set(r.source_type for r in context_results)
        if 'regional_summary' in source_types:
            response += "\n\nRegional analysis data is available for detailed comparison."
        if 'depth_layer' in source_types:
            response += "\nDepth-stratified analysis shows vertical ocean structure."
        if 'float' in source_types:
            response += "\nIndividual float data provides specific instrument details."
        
        return response
    
    def comprehensive_analysis(self, query: str) -> Dict[str, Any]:
        """Perform comprehensive analysis with full RAG pipeline"""
        logger.info(f"🔍 Performing comprehensive analysis for: {query}")
        
        # Get intelligent search results
        vector_results = self.intelligent_query(query, top_k=20)
        
        # Generate comprehensive response
        llm_response = self.generate_comprehensive_response(query, vector_results)
        
        # Analyze query characteristics
        query_type = self._classify_query_type(query)
        
        # Generate follow-up suggestions
        followups = self._generate_intelligent_followups(query, vector_results)
        
        # Compile comprehensive result
        analysis_result = {
            'query': query,
            'query_type': query_type,
            'llm_response': llm_response,
            'data_sources': {
                'total_sources': len(vector_results),
                'active_float_sources': sum(1 for r in vector_results if r.db_type == 'active'),
                'historical_sources': sum(1 for r in vector_results if r.db_type == 'dead'),
                'source_types': list(set(r.source_type for r in vector_results))
            },
            'top_matches': [
                {
                    'source_type': r.source_type,
                    'source_id': r.source_id,
                    'database': r.db_type,
                    'relevance_score': r.score,
                    'preview': r.content[:200] + "..." if len(r.content) > 200 else r.content,
                    'metadata': {k: v for k, v in r.metadata.items() if k in ['region', 'depth_range', 'date', 'location']}
                }
                for r in vector_results[:5]
            ],
            'suggested_followups': followups,
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        return analysis_result
    
    def _classify_query_type(self, query: str) -> str:
        """Classify query type for better processing"""
        query_lower = query.lower()
        
        for query_type, patterns in self.query_patterns.items():
            if any(pattern in query_lower for pattern in patterns):
                return query_type
        
        return 'general'
    
    def _generate_intelligent_followups(self, query: str, results: List[QueryResult]) -> List[str]:
        """Generate intelligent follow-up questions"""
        followups = []
        
        # Extract unique characteristics from results
        regions = set()
        db_types = set()
        source_types = set()
        
        for result in results:
            if 'region' in result.metadata:
                regions.add(result.metadata['region'])
            db_types.add(result.db_type)
            source_types.add(result.source_type)
        
        # Generate contextual follow-ups
        if len(regions) > 1:
            region_list = list(regions)[:2]
            followups.append(f"Compare oceanographic conditions between {' and '.join(region_list)}")
        
        if 'active' in db_types and 'dead' in db_types:
            followups.append("Analyze differences between active and historical float data")
        
        if 'depth_layer' in source_types:
            followups.append("Show vertical ocean structure and depth profiles")
        
        if 'regional_summary' in source_types:
            followups.append("Provide detailed regional analysis and fleet status")
        
        # Add general oceanographic follow-ups
        general_followups = [
            "What are the seasonal patterns in this data?",
            "How does this compare to global ocean conditions?",
            "What is the data quality and measurement uncertainty?",
            "Show time series trends for this region",
            "Explain the oceanographic processes involved"
        ]
        
        followups.extend(general_followups[:3])
        
        return followups[:5]

# Test function
def test_comprehensive_system():
    """Test the comprehensive RAG-LLM system"""
    print("🧪 Testing Comprehensive RAG-LLM System...")
    
    # Initialize system
    groq_api_key = os.getenv('GROQ_API_KEY', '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')
    system = ComprehensiveRAGSystem(groq_api_key=groq_api_key)
    
    # Load or build vector database
    success = system.load_vector_database()
    if not success:
        print("❌ Failed to initialize vector database")
        return
    
    # Test queries
    test_queries = [
        "What is the temperature range in the Arabian Sea from active floats?",
        "Show me all active ARGO floats in the Indian Ocean",
        "Compare salinity between surface and deep water",
        "What is the mixed layer depth in the Bay of Bengal?",
        "How many floats are currently operational?",
        "Explain the thermocline structure in the Indian Ocean"
    ]
    
    for query in test_queries:
        print(f"\n{'='*80}")
        print(f"QUERY: {query}")
        print('='*80)
        
        result = system.comprehensive_analysis(query)
        
        print(f"Query Type: {result['query_classification']}")
        print(f"Data Sources: {result['data_sources']['total_sources']} total")
        print(f"Response:\n{result['llm_response']}")
        
        print("\nTop Matches:")
        for i, match in enumerate(result['top_matches'][:3], 1):
            print(f"{i}. {match['source_type']} from {match['database']} (Score: {match['relevance_score']:.3f})")
        
        print("\nSuggested Follow-ups:")
        for followup in result['suggested_followups'][:3]:
            print(f"  • {followup}")

if __name__ == "__main__":
    test_comprehensive_system()