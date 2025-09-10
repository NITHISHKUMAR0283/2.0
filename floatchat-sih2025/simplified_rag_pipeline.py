#!/usr/bin/env python3
"""
Simplified RAG Pipeline for FloatChat with Groq integration.
Focuses on database queries and Groq LLM without complex vector embeddings.
"""

import asyncio
import sqlite3
import os
import json
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime

# Import our components
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from floatchat.ai.llm.groq_client import GroqClient, RAGContext
from floatchat.ai.nl2sql.query_parser import QueryParser
from floatchat.ai.nl2sql.sql_generator import SQLGenerator

logger = logging.getLogger(__name__)

@dataclass
class SimpleRAGResponse:
    """Simplified RAG response."""
    query: str
    answer: str
    database_results: Optional[List[Dict]] = None
    sql_query: Optional[str] = None
    response_time: float = 0.0
    confidence: float = 0.0
    error: Optional[str] = None

class SimpleRAGPipeline:
    """Simplified RAG pipeline using only database + Groq LLM."""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('GROQ_API_KEY', '')
        self.db_path = self._find_database()
        
        # Initialize components
        self.groq_client = GroqClient({'api_key': self.api_key})
        self.query_parser = QueryParser()
        self.sql_generator = SQLGenerator()
        
        logger.info("Simple RAG Pipeline initialized")
    
    def _find_database(self) -> str:
        """Find the database file."""
        potential_paths = [
            "floatchat_indian_ocean_enhanced.db",
            os.path.join(os.getcwd(), "floatchat_indian_ocean_enhanced.db"),
            "F:/float/floatchat-sih2025/floatchat_indian_ocean_enhanced.db"
        ]
        
        for path in potential_paths:
            if os.path.exists(path):
                logger.info(f"Found database: {path}")
                return path
        
        logger.warning("Database not found")
        return potential_paths[0]  # Default path
    
    def _execute_sql(self, sql_query: str, params: List[Any] = None) -> List[Dict]:
        """Execute SQL query against SQLite database."""
        if not os.path.exists(self.db_path):
            return [{"error": "Database file not found"}]
        
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if params:
                cursor.execute(sql_query, params)
            else:
                cursor.execute(sql_query)
            
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return results
            
        except Exception as e:
            logger.error(f"SQL execution error: {e}")
            return [{"error": str(e)}]
    
    async def process_query(self, user_query: str) -> SimpleRAGResponse:
        """Process user query through simplified RAG pipeline."""
        start_time = datetime.now()
        
        try:
            # Step 1: Parse the natural language query
            parsed_query = self.query_parser.parse(user_query)
            logger.info(f"Parsed query intent: {parsed_query.intent}")
            
            # Step 2: Generate SQL query
            sql_query, params = self.sql_generator.generate_sql(parsed_query)
            logger.info(f"Generated SQL: {sql_query}")
            
            # Step 3: Execute database query
            db_results = self._execute_sql(sql_query, params)
            
            # Step 4: Create context for LLM
            context = RAGContext(
                query=user_query,
                retrieved_documents=[],  # We don't have vector search yet
                sql_query=sql_query,
                database_results=db_results,
                confidence_score=0.8 if db_results and 'error' not in str(db_results[0]) else 0.3
            )
            
            # Step 5: Generate response using Groq LLM
            llm_response = await self.groq_client.generate_response(
                user_query,
                context=context,
                user_type='researcher'
            )
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return SimpleRAGResponse(
                query=user_query,
                answer=llm_response.content if llm_response else "I couldn't generate a response.",
                database_results=db_results[:10],  # Limit results for display
                sql_query=sql_query,
                response_time=processing_time,
                confidence=context.confidence_score
            )
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"RAG pipeline error: {e}")
            
            return SimpleRAGResponse(
                query=user_query,
                answer=f"I encountered an error processing your query: {str(e)}",
                response_time=processing_time,
                error=str(e)
            )
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get basic database statistics."""
        try:
            stats = {}
            
            if not os.path.exists(self.db_path):
                return {"error": "Database not found"}
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get table counts
            tables = ['measurements', 'profiles', 'floats']
            for table in tables:
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    stats[f"{table}_count"] = cursor.fetchone()[0]
                except:
                    stats[f"{table}_count"] = 0
            
            # Get depth range
            try:
                cursor.execute("SELECT MIN(depth_m), MAX(depth_m) FROM measurements WHERE depth_m IS NOT NULL")
                min_depth, max_depth = cursor.fetchone()
                stats['depth_range'] = {'min': min_depth, 'max': max_depth}
            except:
                stats['depth_range'] = {'min': 0, 'max': 0}
            
            conn.close()
            return stats
            
        except Exception as e:
            return {"error": str(e)}
    
    async def test_connection(self) -> bool:
        """Test if the pipeline is working."""
        try:
            # Test database
            stats = self.get_database_stats()
            if 'error' in stats:
                return False
            
            # Test Groq API
            test_response = await self.groq_client.generate_response("Test query")
            if not test_response:
                return False
                
            return True
            
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False

async def main():
    """Test the simplified RAG pipeline."""
    print("Testing Simplified RAG Pipeline")
    print("=" * 40)
    
    # Initialize pipeline
    api_key = os.getenv('GROQ_API_KEY', 'your_groq_api_key_here')
    if api_key == 'your_groq_api_key_here':
        print("Please set GROQ_API_KEY environment variable")
        return
    
    pipeline = SimpleRAGPipeline(api_key)
    
    # Test connection
    print("Testing connection...")
    is_connected = await pipeline.test_connection()
    print(f"Connection: {'✓ OK' if is_connected else '✗ FAILED'}")
    
    # Get database stats
    print("\nDatabase Statistics:")
    stats = pipeline.get_database_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Test query
    print("\nTesting query...")
    test_query = "What is the average temperature in the database?"
    response = await pipeline.process_query(test_query)
    
    print(f"Query: {response.query}")
    print(f"SQL: {response.sql_query}")
    print(f"Response time: {response.response_time:.2f}s")
    print(f"Answer: {response.answer[:200]}...")
    
    if response.database_results:
        print(f"Database results: {len(response.database_results)} records")

if __name__ == "__main__":
    asyncio.run(main())