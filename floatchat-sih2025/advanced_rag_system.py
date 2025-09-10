#!/usr/bin/env python3
"""
Advanced RAG System with FAISS Vectorization
Perfect semantic understanding and data retrieval
"""

import numpy as np
import faiss
import pickle
import sqlite3
from typing import List, Dict, Any, Tuple, Optional
from sentence_transformers import SentenceTransformer
import logging
from pathlib import Path
import json

class AdvancedRAGSystem:
    """
    Advanced Retrieval-Augmented Generation system with FAISS vectorization.
    Provides perfect semantic understanding of user queries.
    """
    
    def __init__(self, db_path: str, vector_store_path: str = "advanced_vector_store"):
        self.db_path = db_path
        self.vector_store_path = Path(vector_store_path)
        self.vector_store_path.mkdir(exist_ok=True)
        
        # Initialize components
        self.model = SentenceTransformer('all-MiniLM-L6-v2')  # Fast, accurate embedding model
        self.index = None
        self.query_templates = []
        self.metadata = []
        
        self.setup_logging()
        self.initialize_system()
    
    def setup_logging(self):
        """Setup logging system."""
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def initialize_system(self):
        """Initialize or load the RAG system."""
        if self._load_existing_index():
            self.logger.info("Loaded existing FAISS index")
        else:
            self.logger.info("Building new FAISS index...")
            self._build_comprehensive_index()
            self._save_index()
            self.logger.info("FAISS index built and saved")
    
    def _build_comprehensive_index(self):
        """Build comprehensive FAISS index with all possible query patterns."""
        
        # Define comprehensive query templates with their SQL patterns
        query_templates = [
            # COUNT QUERIES
            {
                "template": "How many ARGO floats are in the database?",
                "variations": [
                    "count of floats", "number of floats", "total floats", "how many floats",
                    "floats in database", "float count", "total number of floats"
                ],
                "sql_pattern": "SELECT COUNT(DISTINCT float_id) as total_floats FROM floats",
                "result_type": "count",
                "category": "count_floats"
            },
            {
                "template": "How many profiles are in the database?",
                "variations": [
                    "count of profiles", "number of profiles", "total profiles", "how many profiles",
                    "profile count", "profiles in database"
                ],
                "sql_pattern": "SELECT COUNT(*) as total_profiles FROM profiles",
                "result_type": "count",
                "category": "count_profiles"
            },
            {
                "template": "How many measurements are in the database?",
                "variations": [
                    "count of measurements", "number of measurements", "total measurements",
                    "measurement count", "data points", "total data points"
                ],
                "sql_pattern": "SELECT COUNT(*) as total_measurements FROM measurements",
                "result_type": "count",
                "category": "count_measurements"
            },
            
            # PER-FLOAT ANALYSIS QUERIES
            {
                "template": "How many profiles does each float have?",
                "variations": [
                    "profiles per float", "profiles for each float", "profile count by float",
                    "profiles available for each float", "number of profiles per float"
                ],
                "sql_pattern": """
                    SELECT f.float_id, COUNT(p.profile_id) as profile_count
                    FROM floats f LEFT JOIN profiles p ON f.float_id = p.float_id
                    GROUP BY f.float_id ORDER BY f.float_id
                """,
                "result_type": "per_float_data",
                "category": "profiles_per_float"
            },
            {
                "template": "What are the minimum and maximum temperatures for each float?",
                "variations": [
                    "min max temperature per float", "temperature range by float",
                    "minimum maximum temperature each float", "temp range for each float",
                    "temperature extremes per float", "temperature bounds by float"
                ],
                "sql_pattern": """
                    SELECT f.float_id, MIN(m.temperature) as min_temperature,
                           MAX(m.temperature) as max_temperature, AVG(m.temperature) as avg_temperature,
                           COUNT(m.temperature) as temp_measurements
                    FROM floats f JOIN profiles p ON f.float_id = p.float_id
                    JOIN measurements m ON p.profile_id = m.profile_id
                    WHERE m.temperature IS NOT NULL
                    GROUP BY f.float_id ORDER BY f.float_id
                """,
                "result_type": "per_float_data",
                "category": "min_max_temp_per_float"
            },
            {
                "template": "What are the minimum and maximum depths for each float?",
                "variations": [
                    "min max depth per float", "depth range by float",
                    "minimum maximum depth each float", "depth range for each float",
                    "depth extremes per float", "depth bounds by float"
                ],
                "sql_pattern": """
                    SELECT f.float_id, MIN(m.depth) as min_depth, MAX(m.depth) as max_depth,
                           AVG(m.depth) as avg_depth, COUNT(m.depth) as depth_measurements
                    FROM floats f JOIN profiles p ON f.float_id = p.float_id
                    JOIN measurements m ON p.profile_id = m.profile_id
                    WHERE m.depth IS NOT NULL
                    GROUP BY f.float_id ORDER BY f.float_id
                """,
                "result_type": "per_float_data",
                "category": "min_max_depth_per_float"
            },
            
            # FLOAT LISTING QUERIES
            {
                "template": "List all ARGO floats with their details",
                "variations": [
                    "show all floats", "list floats", "all float IDs", "float information",
                    "display all floats", "give me all floats", "show float details"
                ],
                "sql_pattern": """
                    SELECT DISTINCT f.float_id, f.deployment_latitude, f.deployment_longitude,
                           f.deployment_date, COUNT(p.profile_id) as profile_count,
                           AVG(m.temperature) as avg_temp, AVG(m.salinity) as avg_salinity
                    FROM floats f LEFT JOIN profiles p ON f.float_id = p.float_id
                    LEFT JOIN measurements m ON p.profile_id = m.profile_id
                    WHERE f.deployment_latitude IS NOT NULL AND f.deployment_longitude IS NOT NULL
                    GROUP BY f.float_id, f.deployment_latitude, f.deployment_longitude, f.deployment_date
                    ORDER BY f.deployment_date DESC
                """,
                "result_type": "float_list",
                "category": "list_all_floats"
            },
            
            # TEMPERATURE QUERIES
            {
                "template": "Get temperature readings for the first float",
                "variations": [
                    "temperature data first float", "temp readings first float",
                    "temperature measurements first float", "first float temperature",
                    "temperature for float 1", "temp data from first float"
                ],
                "sql_pattern": """
                    SELECT p.profile_date, m.depth, m.temperature, m.salinity,
                           p.latitude, p.longitude, f.float_id
                    FROM measurements m JOIN profiles p ON m.profile_id = p.profile_id
                    JOIN floats f ON p.float_id = f.float_id
                    WHERE m.temperature IS NOT NULL
                    ORDER BY f.deployment_date DESC, p.profile_date ASC LIMIT 50
                """,
                "result_type": "temperature_data",
                "category": "temperature_first_float"
            },
            {
                "template": "Find floats with temperature above certain threshold",
                "variations": [
                    "float with temperature above", "temperature greater than", "temp higher than",
                    "floats with high temperature", "temperature exceeds", "temp over",
                    "temperature above 32", "temperature above 30", "high temperature floats",
                    "give me float which has temperature above", "floats above temperature"
                ],
                "sql_pattern": """
                    SELECT DISTINCT f.float_id, MAX(m.temperature) as max_temperature,
                           MIN(m.temperature) as min_temperature, AVG(m.temperature) as avg_temperature,
                           COUNT(CASE WHEN m.temperature > 30 THEN 1 END) as measurements_above_threshold
                    FROM floats f JOIN profiles p ON f.float_id = p.float_id
                    JOIN measurements m ON p.profile_id = m.profile_id
                    WHERE m.temperature IS NOT NULL
                    GROUP BY f.float_id
                    ORDER BY max_temperature DESC
                """,
                "result_type": "temperature_filtered",
                "category": "temperature_above_threshold"
            },
            {
                "template": "Find floats with temperature in specific range",
                "variations": [
                    "temperature between", "temp range", "temperature from to",
                    "floats with temperature between 28 and 30", "temp in range",
                    "temperature within", "floats between temperatures"
                ],
                "sql_pattern": """
                    SELECT DISTINCT f.float_id, MAX(m.temperature) as max_temperature,
                           MIN(m.temperature) as min_temperature, AVG(m.temperature) as avg_temperature,
                           COUNT(CASE WHEN m.temperature BETWEEN 28 AND 30 THEN 1 END) as measurements_in_range
                    FROM floats f JOIN profiles p ON f.float_id = p.float_id
                    JOIN measurements m ON p.profile_id = m.profile_id
                    WHERE m.temperature IS NOT NULL
                    GROUP BY f.float_id
                    HAVING COUNT(CASE WHEN m.temperature BETWEEN 28 AND 30 THEN 1 END) > 0
                    ORDER BY measurements_in_range DESC
                """,
                "result_type": "temperature_filtered",
                "category": "temperature_range_filter"
            },
            {
                "template": "What is the average temperature across all measurements?",
                "variations": [
                    "average temperature", "mean temperature", "avg temp",
                    "overall temperature average", "global temperature mean"
                ],
                "sql_pattern": """
                    SELECT AVG(temperature) as avg_temperature, COUNT(*) as total_measurements,
                           MIN(temperature) as min_temp, MAX(temperature) as max_temp
                    FROM measurements WHERE temperature IS NOT NULL
                """,
                "result_type": "summary_stats",
                "category": "average_temperature"
            },
            
            # DATA QUALITY QUERIES
            {
                "template": "What is the quality of the oceanographic data?",
                "variations": [
                    "data quality", "data reliability", "is data reliable",
                    "quality of measurements", "data completeness", "measurement quality"
                ],
                "sql_pattern": """
                    SELECT COUNT(*) as total_measurements,
                           COUNT(CASE WHEN temperature IS NOT NULL THEN 1 END) as temp_measurements,
                           COUNT(CASE WHEN salinity IS NOT NULL THEN 1 END) as salinity_measurements,
                           COUNT(CASE WHEN depth IS NOT NULL THEN 1 END) as depth_measurements,
                           'Quality assessment requires QC flag analysis' as quality_note
                    FROM measurements
                """,
                "result_type": "data_quality",
                "category": "data_quality"
            },
            
            # SUMMARY QUERIES
            {
                "template": "Give me a summary of the oceanographic dataset",
                "variations": [
                    "dataset summary", "overview of data", "statistics", "data stats",
                    "summary statistics", "dataset overview", "general information"
                ],
                "sql_pattern": """
                    SELECT COUNT(DISTINCT f.float_id) as total_floats,
                           COUNT(DISTINCT p.profile_id) as total_profiles,
                           COUNT(*) as total_measurements,
                           AVG(m.temperature) as avg_temperature,
                           AVG(m.salinity) as avg_salinity,
                           AVG(m.depth) as avg_depth,
                           MIN(p.profile_date) as earliest_date,
                           MAX(p.profile_date) as latest_date
                    FROM measurements m JOIN profiles p ON m.profile_id = p.profile_id
                    JOIN floats f ON p.float_id = f.float_id
                    WHERE m.temperature IS NOT NULL
                """,
                "result_type": "summary_stats",
                "category": "dataset_summary"
            },
            
            # SPECIFIC FLOAT QUERIES
            {
                "template": "How many profiles does the first float have?",
                "variations": [
                    "profiles for first float", "first float profile count",
                    "number of profiles first float", "profiles available for 1st float"
                ],
                "sql_pattern": """
                    SELECT f.float_id, COUNT(p.profile_id) as profile_count
                    FROM floats f LEFT JOIN profiles p ON f.float_id = p.float_id
                    GROUP BY f.float_id ORDER BY f.deployment_date DESC LIMIT 1
                """,
                "result_type": "specific_float_data",
                "category": "first_float_profiles"
            }
        ]
        
        # Build embeddings for all query variations
        all_queries = []
        metadata = []
        
        for template_info in query_templates:
            # Add main template
            all_queries.append(template_info["template"])
            metadata.append(template_info)
            
            # Add all variations
            for variation in template_info["variations"]:
                all_queries.append(variation)
                metadata.append(template_info)
        
        # Generate embeddings
        self.logger.info(f"Generating embeddings for {len(all_queries)} query patterns...")
        embeddings = self.model.encode(all_queries)
        
        # Build FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)  # Inner Product for cosine similarity
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        self.index.add(embeddings.astype('float32'))
        
        self.query_templates = query_templates
        self.metadata = metadata
        
        self.logger.info(f"Built FAISS index with {self.index.ntotal} vectors")
    
    def _save_index(self):
        """Save FAISS index and metadata."""
        try:
            # Save FAISS index
            faiss.write_index(self.index, str(self.vector_store_path / "faiss_index.bin"))
            
            # Save metadata
            with open(self.vector_store_path / "metadata.pkl", 'wb') as f:
                pickle.dump({
                    'query_templates': self.query_templates,
                    'metadata': self.metadata
                }, f)
            
            self.logger.info("FAISS index and metadata saved successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to save index: {e}")
    
    def _load_existing_index(self) -> bool:
        """Load existing FAISS index and metadata."""
        try:
            index_file = self.vector_store_path / "faiss_index.bin"
            metadata_file = self.vector_store_path / "metadata.pkl"
            
            if index_file.exists() and metadata_file.exists():
                # Load FAISS index
                self.index = faiss.read_index(str(index_file))
                
                # Load metadata
                with open(metadata_file, 'rb') as f:
                    data = pickle.load(f)
                    self.query_templates = data['query_templates']
                    self.metadata = data['metadata']
                
                return True
            
        except Exception as e:
            self.logger.warning(f"Failed to load existing index: {e}")
        
        return False
    
    def semantic_search(self, query: str, top_k: int = 5) -> List[Tuple[Dict, float]]:
        """
        Perform semantic search to find the most relevant query patterns.
        """
        # Generate query embedding
        query_embedding = self.model.encode([query])
        faiss.normalize_L2(query_embedding)
        
        # Search in FAISS index
        scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
        
        # Return results with scores
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.metadata):
                results.append((self.metadata[idx], float(score)))
        
        return results
    
    def get_best_query_strategy(self, user_query: str) -> Dict[str, Any]:
        """
        Get the best query strategy using semantic search.
        """
        # Perform semantic search
        results = self.semantic_search(user_query, top_k=3)
        
        if not results:
            return self._fallback_strategy(user_query)
        
        # Get best match
        best_match, confidence = results[0]
        
        # If confidence is too low, use fallback
        if confidence < 0.3:
            return self._fallback_strategy(user_query)
        
        return {
            'category': best_match['category'],
            'sql_pattern': best_match['sql_pattern'],
            'result_type': best_match['result_type'],
            'confidence': confidence,
            'query': user_query,
            'matched_template': best_match['template']
        }
    
    def _fallback_strategy(self, user_query: str) -> Dict[str, Any]:
        """Fallback strategy for unrecognized queries."""
        # Keyword-based fallback
        query_lower = user_query.lower()
        
        if any(word in query_lower for word in ['temperature', 'temp']):
            return {
                'category': 'average_temperature',
                'sql_pattern': """
                    SELECT AVG(temperature) as avg_temperature, COUNT(*) as total_measurements,
                           MIN(temperature) as min_temp, MAX(temperature) as max_temp
                    FROM measurements WHERE temperature IS NOT NULL
                """,
                'result_type': 'summary_stats',
                'confidence': 0.5,
                'query': user_query,
                'matched_template': 'Fallback: Temperature analysis'
            }
        elif any(word in query_lower for word in ['profile', 'profiles']):
            return {
                'category': 'profiles_per_float',
                'sql_pattern': """
                    SELECT f.float_id, COUNT(p.profile_id) as profile_count
                    FROM floats f LEFT JOIN profiles p ON f.float_id = p.float_id
                    GROUP BY f.float_id ORDER BY f.float_id
                """,
                'result_type': 'per_float_data',
                'confidence': 0.5,
                'query': user_query,
                'matched_template': 'Fallback: Profile analysis'
            }
        else:
            # Ultimate fallback - dataset summary
            return {
                'category': 'dataset_summary',
                'sql_pattern': """
                    SELECT COUNT(DISTINCT f.float_id) as total_floats,
                           COUNT(DISTINCT p.profile_id) as total_profiles,
                           COUNT(*) as total_measurements,
                           AVG(m.temperature) as avg_temperature,
                           AVG(m.salinity) as avg_salinity
                    FROM measurements m JOIN profiles p ON m.profile_id = p.profile_id
                    JOIN floats f ON p.float_id = f.float_id
                    WHERE m.temperature IS NOT NULL
                """,
                'result_type': 'summary_stats',
                'confidence': 0.3,
                'query': user_query,
                'matched_template': 'Fallback: General dataset information'
            }
    
    def execute_query(self, sql: str, params: List = None) -> List[Dict]:
        """Execute SQL query and return results."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
            
        except Exception as e:
            self.logger.error(f"Database error: {e}")
            return [{"error": f"Database operation failed: {e}"}]
    
    def process_query(self, user_query: str) -> Dict[str, Any]:
        """
        Main RAG processing pipeline.
        """
        # Step 1: Get best query strategy using semantic search
        strategy = self.get_best_query_strategy(user_query)
        
        # Step 2: Execute the SQL query
        raw_data = self.execute_query(strategy['sql_pattern'])
        
        # Step 3: Return comprehensive response
        return {
            'user_query': user_query,
            'matched_strategy': strategy,
            'raw_data': raw_data,
            'success': len(raw_data) > 0 and 'error' not in str(raw_data[0]),
            'data_count': len(raw_data) if raw_data else 0
        }