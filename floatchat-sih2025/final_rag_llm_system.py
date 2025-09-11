#!/usr/bin/env python3
"""
Final Production RAG-LLM System for FloatChat
Complete implementation with working LLM models and comprehensive functionality
"""

import os
import sqlite3
import numpy as np
import pandas as pd
import faiss
import json
import pickle
from sentence_transformers import SentenceTransformer
from groq import Groq
import logging
from datetime import datetime
from typing import Dict, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ProductionRAGSystem:
    """Production-ready RAG system for FloatChat"""
    
    def __init__(self, groq_api_key: str):
        self.dead_db = "floatchat_indian_ocean_enhanced.db"
        self.active_db = "floatchat_active_indian_ocean.db"
        self.vector_db = "production_vectors.faiss"
        self.metadata_db = "production_metadata.pkl"
        
        # Initialize LLM with working model
        self.groq_client = Groq(api_key=groq_api_key)
        
        # Initialize embedding model
        logger.info("🤖 Loading embedding model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.embedding_dim = 384
        
        # Data storage
        self.texts = []
        self.metadata = []
        self.faiss_index = None
        
        # Oceanographic knowledge base
        self.ocean_knowledge = {
            'regions': {
                'arabian_sea': ['arabian sea', 'arabian', 'western indian'],
                'bay_of_bengal': ['bay of bengal', 'bengal', 'northeastern'],
                'central_indian': ['central indian', 'tropical indian'],
                'southern_indian': ['southern indian', 'subtropical']
            },
            'parameters': {
                'temperature': ['temp', 'thermal', 'heat', 'warm', 'cold'],
                'salinity': ['salt', 'salinity', 'psu', 'conductivity'],
                'depth': ['depth', 'pressure', 'dbar', 'deep', 'surface'],
                'oxygen': ['oxygen', 'o2', 'dissolved'],
                'chlorophyll': ['chlorophyll', 'chl', 'phytoplankton']
            },
            'processes': {
                'mixing': ['mixed layer', 'mld', 'mixing'],
                'stratification': ['thermocline', 'pycnocline', 'stratification'],
                'seasonal': ['monsoon', 'seasonal', 'annual']
            }
        }
        
        logger.info("✅ Production RAG System initialized")
    
    def build_production_database(self):
        """Build comprehensive production database"""
        logger.info("🏗️ Building production vector database...")
        
        # Extract data from both databases
        self._extract_float_data()
        self._extract_profile_data()
        self._extract_measurement_summaries()
        self._add_knowledge_base()
        
        # Build FAISS index
        self._build_vector_index()
        
        # Save to disk
        self._save_database()
        
        logger.info(f"✅ Built production database with {len(self.texts)} entries")
    
    def _extract_float_data(self):
        """Extract comprehensive float data"""
        # Dead floats
        if os.path.exists(self.dead_db):
            conn = sqlite3.connect(self.dead_db)
            floats_df = pd.read_sql_query("SELECT * FROM floats", conn)
            
            for _, row in floats_df.iterrows():
                text = f"""DEAD ARGO Float {row['float_id']} (WMO {row['wmo_number']}):
Status: DEAD - Historical oceanographic data
Deployment: {row.get('deployment_date')} at {row.get('deployment_latitude', 0):.3f}°N, {row.get('deployment_longitude', 0):.3f}°E
Operation: Collected {row.get('total_profiles', 0)} profiles with {row.get('quality_profiles', 0)} quality-controlled
Last Position: {row.get('last_latitude', 0):.3f}°N, {row.get('last_longitude', 0):.3f}°E
Data Coverage: Temperature, Salinity, Pressure from surface to {row.get('profile_pressure_dbar', 2000)}m
Indian Ocean Region: Comprehensive multi-year oceanographic dataset
Applications: Climate analysis, historical ocean conditions, baseline comparisons"""
                
                self.texts.append(text)
                self.metadata.append({
                    'type': 'float', 'id': row['float_id'], 'db': 'dead', 'status': 'DEAD',
                    'region': 'Indian Ocean', 'profiles': row.get('total_profiles', 0),
                    'lat': row.get('deployment_latitude'), 'lon': row.get('deployment_longitude')
                })
            
            conn.close()
            logger.info(f"✅ Extracted {len(floats_df)} dead floats")
        
        # Active floats
        if os.path.exists(self.active_db):
            conn = sqlite3.connect(self.active_db)
            floats_df = pd.read_sql_query("SELECT * FROM active_floats", conn)
            
            for _, row in floats_df.iterrows():
                text = f"""ACTIVE ARGO Float {row['float_id']} (WMO {row['wmo_number']}):
Status: ACTIVE - Real-time oceanographic monitoring
Current Position: {row.get('last_latitude', 0):.3f}°N, {row.get('last_longitude', 0):.3f}°E
Operating Region: {row.get('operating_region', 'Indian Ocean')}
Operational Health: Battery {row.get('battery_voltage', 0):.1f}V, Success Rate {row.get('transmission_success_rate', 0)*100:.0f}%
Active Duration: {row.get('active_since_days', 0)} days operational
Data Collection: {row.get('total_profiles', 0)} profiles collected, {row.get('quality_profiles', 0)} quality-controlled
Last Transmission: {row.get('last_transmission')}
Measurements: Real-time Temperature, Salinity, Pressure profiles 0-2000m depth
Applications: Weather forecasting, climate monitoring, real-time ocean analysis"""
                
                self.texts.append(text)
                self.metadata.append({
                    'type': 'float', 'id': row['float_id'], 'db': 'active', 'status': 'ACTIVE',
                    'region': row.get('operating_region', 'Indian Ocean'),
                    'profiles': row.get('total_profiles', 0),
                    'lat': row.get('last_latitude'), 'lon': row.get('last_longitude'),
                    'battery': row.get('battery_voltage'), 'days_active': row.get('active_since_days')
                })
            
            conn.close()
            logger.info(f"✅ Extracted {len(floats_df)} active floats")
    
    def _extract_profile_data(self):
        """Extract representative profile data"""
        # Sample profiles from both databases
        for db_path, db_type, table_name in [
            (self.dead_db, 'dead', 'profiles'),
            (self.active_db, 'active', 'active_profiles')
        ]:
            if os.path.exists(db_path):
                conn = sqlite3.connect(db_path)
                
                # Sample diverse profiles
                query = f"""
                SELECT * FROM {table_name} 
                WHERE profile_id IN (
                    SELECT profile_id FROM {table_name} 
                    ORDER BY RANDOM() LIMIT 25
                )
                """
                profiles_df = pd.read_sql_query(query, conn)
                
                for _, row in profiles_df.iterrows():
                    status = "active" if db_type == "active" else "dead"
                    text = f"""Oceanographic Profile from {status} ARGO Float {row['float_id']}:
Measurement Cycle: {row['cycle_number']} recorded on {row['profile_date']}
Geographic Location: {row['latitude']:.3f}°N, {row['longitude']:.3f}°E
Depth Coverage: Surface to {row.get('max_depth', 2000):.0f}m ({row.get('num_levels', 100)} measurement levels)
Water Column Analysis: {row.get('data_mode', 'Real-time')} processing mode
Quality Assessment: Flag {row.get('data_quality_flag', 1)} - {self._get_quality_description(row.get('data_quality_flag', 1))}
Ocean Characteristics: {row.get('water_mass_classification', 'Indian Ocean water mass')}
Mixed Layer Depth: {row.get('mixed_layer_depth', 'Not specified')}m
Data Applications: Temperature-Salinity analysis, water mass identification, vertical structure"""
                    
                    self.texts.append(text)
                    self.metadata.append({
                        'type': 'profile', 'id': row['profile_id'], 'db': db_type,
                        'float_id': row['float_id'], 'cycle': row['cycle_number'],
                        'lat': row['latitude'], 'lon': row['longitude'],
                        'depth': row.get('max_depth', 2000), 'date': row['profile_date']
                    })
                
                conn.close()
                logger.info(f"✅ Extracted {len(profiles_df)} profiles from {db_type} database")
    
    def _extract_measurement_summaries(self):
        """Extract measurement statistics by depth layers"""
        depth_layers = [
            (0, 50, 'Surface Mixed Layer'),
            (50, 200, 'Euphotic Zone'),
            (200, 500, 'Thermocline'),
            (500, 1000, 'Intermediate Water'),
            (1000, 2000, 'Deep Water')
        ]
        
        for db_path, db_type, measurement_table in [
            (self.dead_db, 'dead', 'measurements'),
            (self.active_db, 'active', 'active_measurements')
        ]:
            if os.path.exists(db_path):
                conn = sqlite3.connect(db_path)
                
                for min_depth, max_depth, layer_name in depth_layers:
                    query = f"""
                    SELECT 
                        COUNT(*) as count,
                        AVG(temperature) as avg_temp, MIN(temperature) as min_temp, MAX(temperature) as max_temp,
                        AVG(salinity) as avg_sal, MIN(salinity) as min_sal, MAX(salinity) as max_sal,
                        COUNT(DISTINCT profile_id) as profile_count
                    FROM {measurement_table}
                    WHERE depth BETWEEN {min_depth} AND {max_depth}
                    AND temperature IS NOT NULL AND salinity IS NOT NULL
                    """
                    
                    stats_df = pd.read_sql_query(query, conn)
                    if not stats_df.empty and stats_df['count'].iloc[0] > 0:
                        row = stats_df.iloc[0]
                        status = "active" if db_type == "active" else "historical"
                        
                        text = f"""Indian Ocean {layer_name} ({min_depth}-{max_depth}m) - {status} ARGO data:
Depth Range: {min_depth}m to {max_depth}m - {layer_name}
Data Volume: {int(row['count'])} measurements from {int(row['profile_count'])} profiles
Temperature Statistics: Average {row['avg_temp']:.2f}°C (Range: {row['min_temp']:.2f}°C to {row['max_temp']:.2f}°C)
Salinity Statistics: Average {row['avg_sal']:.2f} PSU (Range: {row['min_sal']:.2f} to {row['max_sal']:.2f} PSU)
Ocean Layer Characteristics: {self._get_layer_description(layer_name)}
Scientific Applications: Vertical ocean structure, water mass analysis, circulation studies
Data Source: {status.title()} ARGO float network in Indian Ocean"""
                        
                        self.texts.append(text)
                        self.metadata.append({
                            'type': 'depth_layer', 'id': f"{min_depth}-{max_depth}m", 'db': db_type,
                            'layer': layer_name, 'min_depth': min_depth, 'max_depth': max_depth,
                            'measurements': int(row['count']), 'profiles': int(row['profile_count']),
                            'temp_avg': row['avg_temp'], 'sal_avg': row['avg_sal']
                        })
                
                conn.close()
                logger.info(f"✅ Extracted depth layer summaries from {db_type} database")
    
    def _add_knowledge_base(self):
        """Add oceanographic knowledge base entries"""
        knowledge_entries = [
            {
                'title': 'ARGO Float Program Overview',
                'content': """ARGO Float Program - Global Ocean Observation System:
The ARGO program is an international collaboration providing real-time observations of ocean temperature, salinity, and pressure.
Indian Ocean Network: Comprehensive coverage from surface to 2000m depth
Active Floats: Real-time data transmission via satellite communication
Data Applications: Weather prediction, climate monitoring, ocean research, fisheries management
Quality Control: Automated and manual quality assessment procedures
Global Impact: Critical for understanding ocean circulation, climate change, and marine ecosystems"""
            },
            {
                'title': 'Indian Ocean Oceanography',
                'content': """Indian Ocean Characteristics and Regional Features:
Arabian Sea: Western region with strong seasonal monsoon influence, upwelling, oxygen minimum zones
Bay of Bengal: Eastern region with river discharge, strong stratification, cyclone activity
Central Indian Ocean: Tropical waters with complex current systems and water mass interactions
Southern Indian Ocean: Subtropical and subantarctic waters, strong westerly winds
Water Masses: Tropical Surface Water, Indian Ocean Central Water, Antarctic Intermediate Water
Seasonal Patterns: Southwest monsoon (June-September), Northeast monsoon (December-March)"""
            },
            {
                'title': 'Ocean Measurement Parameters',
                'content': """ARGO Float Measurement Capabilities and Applications:
Temperature: Surface to deep ocean thermal structure, heat content, warming trends
Salinity: Water mass identification, evaporation-precipitation balance, circulation patterns
Pressure/Depth: Precise depth positioning, water column structure, density calculations
Dissolved Oxygen: Marine ecosystem health, oxygen minimum zones, biogeochemical cycles
pH and Biogeochemistry: Ocean acidification, carbon cycle, marine chemistry
Data Quality: Real-time and delayed mode processing, international standards, error detection"""
            }
        ]
        
        for entry in knowledge_entries:
            self.texts.append(entry['content'])
            self.metadata.append({
                'type': 'knowledge', 'id': entry['title'].lower().replace(' ', '_'),
                'db': 'knowledge', 'title': entry['title']
            })
        
        logger.info("✅ Added oceanographic knowledge base")
    
    def _get_quality_description(self, flag: int) -> str:
        """Get quality flag description"""
        descriptions = {
            1: "Good data - High quality measurements",
            2: "Probably good data - Minor quality issues",
            3: "Probably bad data - Significant quality concerns",
            4: "Bad data - Failed quality control"
        }
        return descriptions.get(flag, "Unknown quality")
    
    def _get_layer_description(self, layer_name: str) -> str:
        """Get ocean layer description"""
        descriptions = {
            'Surface Mixed Layer': 'Wind-driven mixing, direct atmosphere interaction, diurnal variations',
            'Euphotic Zone': 'Light penetration zone, primary productivity, seasonal thermocline development',
            'Thermocline': 'Rapid temperature decrease, density stratification, water mass formation',
            'Intermediate Water': 'Water mass mixing zone, nutrient distribution, circulation pathways',
            'Deep Water': 'Cold dense water masses, minimal temporal variation, long-term climate signals'
        }
        return descriptions.get(layer_name, 'Ocean water layer with distinct characteristics')
    
    def _build_vector_index(self):
        """Build optimized FAISS vector index"""
        logger.info("🧠 Generating embeddings...")
        
        # Generate embeddings in batches
        embeddings = self.embedding_model.encode(self.texts, convert_to_numpy=True, show_progress_bar=True)
        
        # Normalize for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Build FAISS index
        logger.info("🔍 Building FAISS index...")
        self.faiss_index = faiss.IndexFlatIP(self.embedding_dim)
        self.faiss_index.add(embeddings)
        
        logger.info(f"✅ Built FAISS index with {embeddings.shape[0]} vectors")
    
    def _save_database(self):
        """Save vector database to disk"""
        faiss.write_index(self.faiss_index, self.vector_db)
        with open(self.metadata_db, 'wb') as f:
            pickle.dump(self.metadata, f)
        logger.info("💾 Saved production database to disk")
    
    def load_database(self):
        """Load or build vector database"""
        if os.path.exists(self.vector_db) and os.path.exists(self.metadata_db):
            logger.info("📚 Loading existing vector database...")
            self.faiss_index = faiss.read_index(self.vector_db)
            with open(self.metadata_db, 'rb') as f:
                self.metadata = pickle.load(f)
            # Rebuild texts for query enhancement
            self.texts = [''] * len(self.metadata)  # Placeholder
            logger.info(f"✅ Loaded database with {len(self.metadata)} entries")
        else:
            logger.info("🏗️ Building new vector database...")
            self.build_production_database()
    
    def enhanced_query(self, query: str, top_k: int = 10):
        """Enhanced query processing with domain knowledge"""
        if self.faiss_index is None:
            self.load_database()
        
        # Enhance query with oceanographic context
        enhanced = self._enhance_query(query)
        
        # Generate embedding and search
        query_embedding = self.embedding_model.encode([enhanced])
        faiss.normalize_L2(query_embedding)
        scores, indices = self.faiss_index.search(query_embedding, top_k)
        
        # Process results
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.metadata):
                metadata = self.metadata[idx]
                results.append({
                    'metadata': metadata,
                    'score': float(score),
                    'text': self._generate_result_text(metadata)
                })
        
        # Re-rank based on query characteristics
        results = self._rerank_results(query, results)
        
        return results
    
    def _enhance_query(self, query: str) -> str:
        """Enhance query with oceanographic domain knowledge"""
        enhanced = query.lower()
        
        # Add regional context
        for region, terms in self.ocean_knowledge['regions'].items():
            for term in terms:
                if term in enhanced:
                    enhanced += f" {region.replace('_', ' ')} indian ocean"
                    break
        
        # Add parameter context
        for param, terms in self.ocean_knowledge['parameters'].items():
            for term in terms:
                if term in enhanced:
                    enhanced += f" {param} oceanographic measurement"
                    break
        
        # Add status context
        if any(word in enhanced for word in ['active', 'current', 'operational', 'real-time']):
            enhanced += " active float real-time monitoring"
        elif any(word in enhanced for word in ['dead', 'historical', 'past']):
            enhanced += " dead float historical data"
        
        # Add ARGO context
        enhanced += " argo float oceanographic data"
        
        return enhanced
    
    def _generate_result_text(self, metadata: Dict) -> str:
        """Generate result text from metadata"""
        if metadata['type'] == 'float':
            return f"{metadata['status']} ARGO Float {metadata['id']} in {metadata['region']} with {metadata['profiles']} profiles"
        elif metadata['type'] == 'profile':
            return f"Oceanographic profile from Float {metadata['float_id']} at {metadata['lat']:.2f}°N, {metadata['lon']:.2f}°E"
        elif metadata['type'] == 'depth_layer':
            return f"{metadata['layer']} ({metadata['min_depth']}-{metadata['max_depth']}m) with {metadata['measurements']} measurements"
        elif metadata['type'] == 'knowledge':
            return f"Oceanographic knowledge: {metadata['title']}"
        else:
            return f"Oceanographic data: {metadata['type']} {metadata['id']}"
    
    def _rerank_results(self, query: str, results: list) -> list:
        """Re-rank results based on query characteristics"""
        query_lower = query.lower()
        
        # Boost relevant results
        for result in results:
            metadata = result['metadata']
            
            # Boost active float results for active queries
            if any(word in query_lower for word in ['active', 'current', 'operational']) and metadata.get('db') == 'active':
                result['score'] += 0.1
            
            # Boost regional results for regional queries
            if any(region in query_lower for region in ['arabian', 'bengal', 'bay']) and 'region' in metadata:
                if any(region in metadata['region'].lower() for region in ['arabian', 'bengal']):
                    result['score'] += 0.1
            
            # Boost depth layer results for depth queries
            if any(word in query_lower for word in ['depth', 'deep', 'surface', 'layer']) and metadata['type'] == 'depth_layer':
                result['score'] += 0.1
        
        # Sort by enhanced scores
        results.sort(key=lambda x: x['score'], reverse=True)
        return results
    
    def generate_llm_response(self, query: str, results: list) -> str:
        """Generate comprehensive LLM response"""
        # Prepare context from top results
        context_pieces = []
        for i, result in enumerate(results[:5], 1):
            context_pieces.append(f"[Source {i}] {result['text']}")
        
        context = "\n\n".join(context_pieces)
        
        prompt = f"""You are an expert oceanographer analyzing ARGO float data from the Indian Ocean. 
Provide a comprehensive, accurate response based on the following data.

ARGO FLOAT DATA CONTEXT:
{context}

USER QUESTION: {query}

Provide a detailed, scientifically accurate response that:
1. Directly answers the user's question
2. Includes specific data points and measurements when available
3. Explains oceanographic concepts clearly
4. Mentions relevant locations, depths, and parameters
5. Suggests related analyses or follow-up questions
"""
        
        try:
            # Use a working model
            response = self.groq_client.chat.completions.create(
                model="llama-3.1-8b-instant",  # Updated to current working model
                messages=[
                    {"role": "system", "content": "You are an expert oceanographer specializing in ARGO float data analysis from the Indian Ocean."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"LLM error: {e}")
            # Enhanced fallback response
            return self._generate_enhanced_fallback(query, results)
    
    def _generate_enhanced_fallback(self, query: str, results: list) -> str:
        """Generate enhanced fallback response"""
        if not results:
            return f"""No specific ARGO float data found for: "{query}"

Try asking about:
• Active floats in the Indian Ocean
• Temperature or salinity measurements
• Specific regions like Arabian Sea or Bay of Bengal
• Depth profiles or vertical structure
• Float operational status and data quality"""
        
        response = f"""ARGO Float Data Analysis for: "{query}"

Found {len(results)} relevant data sources:

"""
        
        # Categorize results
        active_floats = [r for r in results if r['metadata'].get('db') == 'active']
        dead_floats = [r for r in results if r['metadata'].get('db') == 'dead']
        depth_data = [r for r in results if r['metadata']['type'] == 'depth_layer']
        
        if active_floats:
            response += f"Active Floats ({len(active_floats)}): Real-time oceanographic monitoring\n"
            for r in active_floats[:2]:
                response += f"  • {r['text']}\n"
        
        if dead_floats:
            response += f"\nHistorical Data ({len(dead_floats)}): Long-term oceanographic records\n"
            for r in dead_floats[:2]:
                response += f"  • {r['text']}\n"
        
        if depth_data:
            response += f"\nDepth Analysis ({len(depth_data)}): Vertical ocean structure\n"
            for r in depth_data[:2]:
                response += f"  • {r['text']}\n"
        
        response += "\nRecommended follow-up queries:\n"
        response += "• Compare conditions between different regions\n"
        response += "• Analyze seasonal or temporal patterns\n"
        response += "• Examine specific depth layers or parameters"
        
        return response
    
    def comprehensive_analysis(self, query: str) -> Dict:
        """Complete analysis pipeline"""
        logger.info(f"🔍 Analyzing: {query}")
        
        # Search and retrieve
        results = self.enhanced_query(query, top_k=15)
        
        # Generate LLM response
        llm_response = self.generate_llm_response(query, results)
        
        # Compile analysis
        analysis = {
            'query': query,
            'timestamp': datetime.now().isoformat(),
            'response': llm_response,
            'data_summary': {
                'total_sources': len(results),
                'active_floats': len([r for r in results if r['metadata'].get('db') == 'active']),
                'historical_data': len([r for r in results if r['metadata'].get('db') == 'dead']),
                'depth_layers': len([r for r in results if r['metadata']['type'] == 'depth_layer']),
                'knowledge_base': len([r for r in results if r['metadata']['type'] == 'knowledge'])
            },
            'top_sources': [
                {
                    'type': r['metadata']['type'],
                    'database': r['metadata']['db'],
                    'relevance': r['score'],
                    'description': r['text'][:200] + "..."
                }
                for r in results[:5]
            ],
            'suggestions': self._generate_suggestions(query, results)
        }
        
        return analysis
    
    def _generate_suggestions(self, query: str, results: list) -> list:
        """Generate intelligent follow-up suggestions"""
        suggestions = []
        
        # Extract characteristics from results
        regions = set()
        has_active = any(r['metadata'].get('db') == 'active' for r in results)
        has_dead = any(r['metadata'].get('db') == 'dead' for r in results)
        has_depth = any(r['metadata']['type'] == 'depth_layer' for r in results)
        
        for r in results:
            if 'region' in r['metadata']:
                regions.add(r['metadata']['region'])
        
        # Generate contextual suggestions
        if len(regions) > 1:
            region_list = list(regions)[:2]
            suggestions.append(f"Compare oceanographic conditions between {' and '.join(region_list)}")
        
        if has_active and has_dead:
            suggestions.append("Analyze differences between active real-time and historical data")
        
        if has_depth:
            suggestions.append("Examine vertical ocean structure and depth-specific patterns")
        
        # Add general suggestions
        general_suggestions = [
            "Show seasonal patterns and temporal trends",
            "Analyze data quality and measurement uncertainty",
            "Examine regional circulation and water mass characteristics",
            "Compare with global ocean conditions and climate patterns"
        ]
        
        suggestions.extend(general_suggestions[:3])
        return suggestions[:5]

def main():
    """Main testing function"""
    print("🌊 FloatChat Production RAG-LLM System")
    print("="*60)
    
    # Initialize system
    groq_api_key = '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'
    rag_system = ProductionRAGSystem(groq_api_key)
    
    # Build/load database
    rag_system.load_database()
    
    # Test comprehensive queries
    test_queries = [
        "What active ARGO floats are currently operating in the Indian Ocean?",
        "Show me temperature and salinity data from the Arabian Sea",
        "Compare oceanographic conditions between active and historical floats",
        "What is the vertical structure of the ocean in the Bay of Bengal?",
        "How many operational floats are monitoring the Indian Ocean?",
        "Explain the mixed layer depth characteristics in different regions"
    ]
    
    for query in test_queries:
        print(f"\n{'='*80}")
        print(f"🔍 QUERY: {query}")
        print('='*80)
        
        analysis = rag_system.comprehensive_analysis(query)
        
        print(f"📊 DATA SUMMARY:")
        print(f"   Total Sources: {analysis['data_summary']['total_sources']}")
        print(f"   Active Floats: {analysis['data_summary']['active_floats']}")
        print(f"   Historical Data: {analysis['data_summary']['historical_data']}")
        print(f"   Depth Layers: {analysis['data_summary']['depth_layers']}")
        
        print(f"\n🤖 RESPONSE:")
        print(analysis['response'])
        
        print(f"\n💡 SUGGESTIONS:")
        for i, suggestion in enumerate(analysis['suggestions'][:3], 1):
            print(f"   {i}. {suggestion}")
        
        print(f"\n📋 TOP SOURCES:")
        for i, source in enumerate(analysis['top_sources'][:3], 1):
            print(f"   {i}. {source['type']} from {source['database']} (Score: {source['relevance']:.3f})")

if __name__ == "__main__":
    main()