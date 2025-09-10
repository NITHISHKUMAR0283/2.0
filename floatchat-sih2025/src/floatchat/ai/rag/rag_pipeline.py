
"""
Production RAG (Retrieval-Augmented Generation) pipeline for oceanographic queries.
Integrates multi-modal embeddings, vector search, and LLM reasoning.
"""

import asyncio
import logging
from typing import Dict, List, Optional, Union, Tuple, Any
from datetime import datetime
from dataclasses import dataclass
import json
from cachetools import TTLCache

from ..embeddings import MultiModalEmbeddingGenerator, MultiModalData
from ..vector_database.faiss_vector_store import FAISSVectorStore, SearchQuery, SearchResult
from ...core.config import get_settings
from ..nl2sql.query_parser import QueryParser
from ..nl2sql.sql_generator import SQLGenerator
from ..llm.groq_client import GroqClient

logger = logging.getLogger(__name__)


@dataclass
class RAGContext:
    """Context retrieved for RAG pipeline."""
    query: str
    retrieved_documents: List[SearchResult]
    sql_query: Optional[str] = None
    database_results: Optional[List[Dict]] = None
    metadata: Optional[Dict] = None
    confidence_score: float = 0.0


@dataclass
class RAGResponse:
    """Complete RAG pipeline response."""
    query: str
    answer: str
    context: RAGContext
    sources: List[Dict]
    confidence: float
    processing_time: float
    suggestions: List[str]


class ContextRetriever:
    """Advanced context retrieval with multi-stage filtering."""
    
    def __init__(self, vector_store: FAISSVectorStore, embedding_generator: MultiModalEmbeddingGenerator):
        self.vector_store = vector_store
        self.embedding_generator = embedding_generator
        
    async def retrieve_context(self, query: str, k: int = 20, 
                             filters: Optional[Dict] = None) -> RAGContext:
        """Retrieve relevant context for query."""
        
        # Generate query embedding
        query_data = MultiModalData(text_description=query)
        query_embedding, _ = await self.embedding_generator.generate_embedding(query_data)
        
        # Create search query
        search_query = SearchQuery(
            query_embedding=query_embedding,
            k=k,
            filter_criteria=filters,
            search_type='hybrid',
            rerank=True
        )
        
        # Retrieve similar documents
        search_results = await self.vector_store.search(search_query)
        
        # Calculate confidence based on similarity scores
        confidence = self._calculate_context_confidence(search_results)
        
        return RAGContext(
            query=query,
            retrieved_documents=search_results,
            confidence_score=confidence
        )
    
    def _calculate_context_confidence(self, results: List[SearchResult]) -> float:
        """Calculate confidence in retrieved context."""
        if not results:
            return 0.0
        
        # Base confidence on similarity scores and result diversity
        avg_score = sum(r.score for r in results) / len(results)
        score_variance = sum((r.score - avg_score) ** 2 for r in results) / len(results)
        
        # Higher confidence for high average scores with some diversity
        confidence = min(1.0, avg_score * 0.8 + (1.0 - score_variance) * 0.2)
        return confidence


class RAGPipeline:
    """Production RAG pipeline orchestrator."""
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.settings = get_settings()
        
        # Initialize components (will be set up in initialize())
        self.embedding_generator = None
        self.vector_store = None
        self.context_retriever = None
        self.query_parser = None
        self.sql_generator = None
        self.groq_client = None
        self.db_connection = None

        # Add a cache with a TTL (Time To Live) of 10 minutes
        self.cache = TTLCache(maxsize=100, ttl=600)
        
        # Performance tracking
        self.pipeline_stats = {
            'total_queries': 0,
            'avg_response_time': 0.0,
            'success_rate': 0.0,
            'avg_confidence': 0.0,
            'cache_hits': 0,
        }
        
        logger.info("RAG Pipeline initialized")
    
    async def initialize(self):
        """Initialize RAG pipeline components."""
        try:
            # Initialize embedding generator
            self.embedding_generator = MultiModalEmbeddingGenerator(self.config.get('embeddings', {}))
            await self.embedding_generator.initialize()
            
            # Initialize vector store
            dimensions = self.config.get('embedding_dimensions', 768)
            self.vector_store = FAISSVectorStore(
                dimensions=dimensions,
                index_type=self.config.get('index_type', 'IVF'),
                config=self.config.get('vector_store', {})
            )
            await self.vector_store.initialize_index(expected_size=100000)
            
            # Initialize context retriever
            self.context_retriever = ContextRetriever(self.vector_store, self.embedding_generator)
            
            # Initialize NL2SQL components
            self.query_parser = QueryParser()
            self.sql_generator = SQLGenerator()

            # Initialize Groq client
            self.groq_client = GroqClient()

            # Initialize database connection
            self.db_connection = await self._get_db_connection()

            logger.info("RAG Pipeline components initialized successfully")
            
        except Exception as e:
            logger.error(f"RAG Pipeline initialization failed: {e}")
            raise

    async def _get_db_connection(self):
        import sqlite3
        import os
        try:
            # Try multiple potential database paths
            potential_paths = [
                "floatchat_indian_ocean_enhanced.db",
                os.path.join(os.getcwd(), "floatchat_indian_ocean_enhanced.db"),
                "F:\\float\\floatchat-sih2025\\floatchat_indian_ocean_enhanced.db"
            ]
            
            for db_path in potential_paths:
                if os.path.exists(db_path):
                    logger.info(f"Found database at: {db_path}")
                    conn = sqlite3.connect(db_path)
                    conn.row_factory = sqlite3.Row  # Enable column access by name
                    return conn
            
            logger.error(f"Database not found at any of these paths: {potential_paths}")
            return None
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return None

    async def process_query(self, query: str, context: Optional[Dict] = None) -> RAGResponse:
        """Process complete RAG query with context retrieval and generation."""
        # Check cache first
        if query in self.cache:
            self.pipeline_stats['cache_hits'] += 1
            return self.cache[query]

        start_time = datetime.now()
        
        try:
            # Stage 1: Context Retrieval from Vector DB
            vector_context = await self.context_retriever.retrieve_context(
                query=query,
                k=self.config.get('retrieval_k', 15),
                filters=context.get('filters') if context else None
            )
            
            # Stage 2: Query Understanding & SQL Generation
            parsed_query = self.query_parser.parse(query)
            sql_query, params = self.sql_generator.generate_sql(parsed_query)
            
            # Execute SQL query
            db_results = None
            if sql_query and self.db_connection:
                db_results = await self._execute_sql_query(sql_query, params)

            # Combine contexts
            rag_context = self._combine_contexts(vector_context, sql_query, db_results)

            # Stage 3: LLM Response Generation
            answer = await self._generate_answer(query, rag_context)
            
            # Stage 4: Response Post-processing
            sources = self._extract_sources(rag_context)
            suggestions = await self._generate_suggestions(query, rag_context)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            response = RAGResponse(
                query=query,
                answer=answer,
                context=rag_context,
                sources=sources,
                confidence=rag_context.confidence_score,
                processing_time=processing_time,
                suggestions=suggestions
            )
            
            # Update statistics
            self._update_pipeline_stats(response)
            
            # Cache the response before returning
            self.cache[query] = response
            return response
            
        except Exception as e:
            logger.error(f"RAG query processing failed: {e}")
            return RAGResponse(
                query=query,
                answer=f"I encountered an error processing your query: {str(e)}",
                context=RAGContext(query=query, retrieved_documents=[]),
                sources=[],
                confidence=0.0,
                processing_time=0.0,
                suggestions=[]
            )

    def _combine_contexts(self, vector_context: RAGContext, sql_query: str, db_results: List[Dict]) -> RAGContext:
        """Combines context from vector search and database query."""
        vector_context.sql_query = sql_query
        vector_context.database_results = db_results
        return vector_context

    async def _execute_sql_query(self, sql_query: str, params: List[Any]) -> List[Dict]:
        """Executes the generated SQL query against the database."""
        try:
            if not self.db_connection:
                logger.error("No database connection available")
                return [{"error": "No database connection"}]
                
            cursor = self.db_connection.cursor()
            cursor.execute(sql_query, params)
            
            # Handle both Row objects and regular tuples
            if hasattr(cursor, 'description') and cursor.description:
                columns = [description[0] for description in cursor.description]
                results = []
                for row in cursor.fetchall():
                    if hasattr(row, 'keys'):  # SQLite Row object
                        results.append(dict(row))
                    else:  # Regular tuple
                        results.append(dict(zip(columns, row)))
                return results
            else:
                return []
        except Exception as e:
            logger.error(f"SQL query execution failed: {e}")
            return [{"error": str(e)}]

    async def _generate_answer(self, query: str, context: RAGContext) -> str:
        """Generate answer using LLM with combined context."""
        llm_context_parts = []
        if context.retrieved_documents:
            llm_context_parts.append("Similar data points found in the vector database:")
            llm_context_parts.append(json.dumps([doc.metadata for doc in context.retrieved_documents[:3]], indent=2))

        if context.database_results:
            llm_context_parts.append("Direct data from the database based on your query:")
            llm_context_parts.append(json.dumps(context.database_results, indent=2))

        if not llm_context_parts:
            return "I couldn't find any relevant information for your query in the ARGO database."

        llm_context = "\n\n".join(llm_context_parts)

        response = await self.groq_client.generate_response(
            query=query,
            context=llm_context
        )
        
        return response.content if response else "I am sorry, I could not generate a response."
    
    def _extract_sources(self, context: RAGContext) -> List[Dict]:
        """Extract source information from retrieved context."""
        sources = []
        for i, result in enumerate(context.retrieved_documents[:5]):
            source = {
                'id': result.id,
                'relevance_score': result.score,
                'metadata': result.metadata or {},
                'rank': i + 1
            }
            sources.append(source)
        return sources
    
    async def _generate_suggestions(self, query: str, context: RAGContext) -> List[str]:
        """Generate follow-up query suggestions."""
        suggestions = [
            "Show temperature profiles for this region",
            "Compare salinity data across different seasons", 
            "Display ARGO float trajectories",
            "Analyze water mass characteristics",
            "Show data quality statistics"
        ]
        return suggestions[:3]
    
    def _update_pipeline_stats(self, response: RAGResponse):
        """Update pipeline performance statistics."""
        self.pipeline_stats['total_queries'] += 1
        total = self.pipeline_stats['total_queries']
        prev_avg = self.pipeline_stats['avg_response_time']
        new_avg = (prev_avg * (total - 1) + response.processing_time) / total
        self.pipeline_stats['avg_response_time'] = new_avg
        success_queries = sum(1 for _ in range(total) if response.confidence > 0.5)
        self.pipeline_stats['success_rate'] = success_queries / total
        prev_conf = self.pipeline_stats['avg_confidence']
        new_conf = (prev_conf * (total - 1) + response.confidence) / total
        self.pipeline_stats['avg_confidence'] = new_conf
    
    async def add_documents_to_index(self, documents: List[Tuple[Any, Dict]]):
        """Add new documents to the vector index."""
        if not self.embedding_generator or not self.vector_store:
            raise RuntimeError("RAG pipeline not initialized")
        # For now, return success without implementing full vector indexing
        logger.info(f"Would add {len(documents)} documents to vector index")
        return True
    
    def get_pipeline_stats(self) -> Dict:
        """Get RAG pipeline performance statistics."""
        return self.pipeline_stats.copy()
    
    async def save_pipeline(self, save_path: str):
        """Save RAG pipeline state."""
        from pathlib import Path
        save_dir = Path(save_path)
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # Save pipeline statistics
        with open(save_dir / 'pipeline_stats.json', 'w') as f:
            json.dump(self.get_pipeline_stats(), f, indent=2)
        logger.info(f"RAG pipeline stats saved to {save_path}")
    
    async def close(self):
        """Clean up RAG pipeline resources."""
        if self.vector_store:
            await self.vector_store.close()
        logger.info("RAG pipeline closed")
