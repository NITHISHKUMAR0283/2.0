#!/usr/bin/env python3
"""
Enhanced FAISS-Powered RAG System for FloatChat
Implements comprehensive RAG with conversation memory, advanced NL2SQL, and FAISS vector search
Smart India Hackathon 2025 - Complete LLM Accuracy Solution
"""

import asyncio
import numpy as np
import logging
import sqlite3
import json
import os
import time
import re
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
import pickle
from pathlib import Path

# Import advanced prompt system
from advanced_nl2sql_prompt import build_nl2sql_prompt

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

@dataclass
class ConversationTurn:
    """Single conversation turn with context."""
    user_query: str
    ai_response: str
    sql_generated: Optional[str]
    db_results_count: int
    timestamp: datetime
    confidence_score: float
    
@dataclass
class RAGDocument:
    """Document in RAG system."""
    id: str
    content: str
    embedding: np.ndarray
    metadata: Dict
    float_id: Optional[str] = None
    profile_id: Optional[str] = None

@dataclass
class SearchContext:
    """Context from vector search."""
    query: str
    similar_documents: List[RAGDocument]
    conversation_context: List[ConversationTurn]
    confidence_score: float

class ConversationMemoryManager:
    """Advanced conversation memory with context awareness."""
    
    def __init__(self, max_turns: int = 10):
        self.max_turns = max_turns
        self.conversation_history: deque = deque(maxlen=max_turns)
        self.session_context = {}
        self.user_preferences = {}
        
    def add_turn(self, turn: ConversationTurn):
        """Add conversation turn to memory."""
        self.conversation_history.append(turn)
        
        # Extract context patterns
        self._update_session_context(turn)
    
    def _update_session_context(self, turn: ConversationTurn):
        """Update session context from conversation turn."""
        query_lower = turn.user_query.lower()
        
        # Track user interests
        if 'temperature' in query_lower:
            self.user_preferences['interested_in_temperature'] = True
        if 'salinity' in query_lower:
            self.user_preferences['interested_in_salinity'] = True
        if 'float' in query_lower and re.search(r'\d{7}', turn.user_query):
            # Extract float ID
            float_match = re.search(r'(\d{7})', turn.user_query)
            if float_match:
                self.session_context['current_float'] = float_match.group(1)
    
    def get_relevant_context(self, current_query: str) -> List[ConversationTurn]:
        """Get relevant conversation history for current query."""
        if not self.conversation_history:
            return []
        
        # Simple relevance: return recent turns
        return list(self.conversation_history)[-3:]  # Last 3 turns
    
    def get_session_summary(self) -> Dict:
        """Get session summary for context."""
        return {
            'total_queries': len(self.conversation_history),
            'current_float': self.session_context.get('current_float'),
            'user_interests': list(self.user_preferences.keys()),
            'avg_confidence': np.mean([t.confidence_score for t in self.conversation_history]) if self.conversation_history else 0.0
        }

class FAISSVectorDatabase:
    """Production FAISS vector database implementation."""
    
    def __init__(self, dimension: int = 768):
        self.dimension = dimension
        self.index = None
        self.documents: Dict[int, RAGDocument] = {}
        self.next_id = 0
        
        # Performance tracking
        self.search_stats = {
            'total_searches': 0,
            'avg_search_time': 0.0,
            'successful_searches': 0
        }
        
        self._initialize_faiss()
    
    def _initialize_faiss(self):
        """Initialize FAISS index."""
        try:
            import faiss
            
            # Use IVF index for production performance
            quantizer = faiss.IndexFlatIP(self.dimension)  # Inner product for cosine similarity
            self.index = faiss.IndexIVFFlat(quantizer, self.dimension, 100)  # 100 clusters
            
            logger.info(f"FAISS vector database initialized: {self.dimension}D")
            
        except ImportError:
            logger.warning("FAISS not available, using simple similarity search")
            self.index = None
    
    def add_document(self, document: RAGDocument) -> bool:
        """Add document to vector database."""
        try:
            if self.index is None:
                # Simple storage without FAISS
                self.documents[self.next_id] = document
                self.next_id += 1
                return True
            
            # Normalize embedding
            embedding = document.embedding.reshape(1, -1)
            embedding = embedding / (np.linalg.norm(embedding) + 1e-8)
            
            # Train index if needed
            if not self.index.is_trained and len(self.documents) >= 100:
                # Get training data
                embeddings = np.array([doc.embedding for doc in self.documents.values()])
                embeddings = embeddings / (np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-8)
                self.index.train(embeddings)
                
                # Add existing documents
                self.index.add(embeddings)
                logger.info(f"FAISS index trained with {len(embeddings)} vectors")
            
            # Add new document
            if self.index.is_trained:
                self.index.add(embedding)
            
            self.documents[self.next_id] = document
            self.next_id += 1
            return True
            
        except Exception as e:
            logger.error(f"Failed to add document: {e}")
            return False
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[RAGDocument]:
        """Search for similar documents."""
        start_time = time.time()
        self.search_stats['total_searches'] += 1
        
        try:
            if not self.documents:
                return []
            
            if self.index is None or not self.index.is_trained:
                # Fallback to simple cosine similarity
                return self._simple_search(query_embedding, k)
            
            # FAISS search
            query_vector = query_embedding.reshape(1, -1)
            query_vector = query_vector / (np.linalg.norm(query_vector) + 1e-8)
            
            distances, indices = self.index.search(query_vector, k)
            
            results = []
            for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
                if idx >= 0 and idx in self.documents:
                    results.append(self.documents[idx])
            
            search_time = time.time() - start_time
            self._update_search_stats(search_time, len(results) > 0)
            
            return results
            
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return self._simple_search(query_embedding, k)
    
    def _simple_search(self, query_embedding: np.ndarray, k: int) -> List[RAGDocument]:
        """Fallback similarity search without FAISS."""
        similarities = []
        
        for doc_id, document in self.documents.items():
            # Cosine similarity
            similarity = np.dot(query_embedding, document.embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(document.embedding) + 1e-8
            )
            similarities.append((similarity, document))
        
        # Sort by similarity
        similarities.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in similarities[:k]]
    
    def _update_search_stats(self, search_time: float, success: bool):
        """Update search statistics."""
        if success:
            self.search_stats['successful_searches'] += 1
        
        total = self.search_stats['total_searches']
        prev_avg = self.search_stats['avg_search_time']
        new_avg = (prev_avg * (total - 1) + search_time) / total
        self.search_stats['avg_search_time'] = new_avg
    
    def get_stats(self) -> Dict:
        """Get database statistics."""
        return {
            'total_documents': len(self.documents),
            'search_stats': self.search_stats,
            'index_trained': self.index.is_trained if self.index else False,
            'total_vectors': self.index.ntotal if self.index else len(self.documents)
        }

class SimpleEmbeddingGenerator:
    """Simple embedding generator for RAG documents."""
    
    def __init__(self):
        self.dimension = 768
        self._word_vectors = {}
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """Generate simple hash-based embedding."""
        # Create deterministic hash-based embedding
        text_hash = hashlib.md5(text.encode()).hexdigest()
        
        # Convert hash to numbers
        numbers = [int(text_hash[i:i+2], 16) for i in range(0, min(32, len(text_hash)), 2)]
        
        # Pad to dimension
        while len(numbers) < self.dimension:
            numbers.extend(numbers[:self.dimension-len(numbers)])
        
        embedding = np.array(numbers[:self.dimension], dtype=np.float32)
        return embedding / (np.linalg.norm(embedding) + 1e-8)

class EnhancedFloatChatRAG:
    """Enhanced FloatChat RAG system with FAISS and conversation memory."""
    
    def __init__(self, db_path: str = "floatchat_indian_ocean_enhanced.db"):
        self.db_path = db_path
        self.db_connection = None
        
        # Initialize components
        self.vector_db = FAISSVectorDatabase()
        self.embedding_generator = SimpleEmbeddingGenerator()
        self.memory_manager = ConversationMemoryManager()
        
        # System statistics
        self.system_stats = {
            'total_queries': 0,
            'successful_queries': 0,
            'avg_response_time': 0.0,
            'rag_queries': 0,
            'fallback_responses': 0,
            'nl2sql_success_rate': 0.0
        }
        
        # Initialize Groq client
        self.groq_client = None
        self._init_groq_client()
        
        # Initialize database
        self._init_database()
        
        # Index database content for RAG
        asyncio.create_task(self._index_database_content())
    
    def _init_groq_client(self):
        """Initialize Groq client."""
        try:
            from groq import AsyncGroq
            api_key = os.getenv('GROQ_API_KEY')
            if api_key:
                self.groq_client = AsyncGroq(api_key=api_key)
                logger.info("Groq client initialized successfully")
            else:
                logger.warning("GROQ_API_KEY not found, using fallback responses")
        except ImportError:
            logger.warning("Groq library not installed, using fallback responses")
        except Exception as e:
            logger.error(f"Failed to initialize Groq client: {e}")
    
    def _init_database(self):
        """Initialize database connection."""
        try:
            if os.path.exists(self.db_path):
                self.db_connection = sqlite3.connect(self.db_path)
                self.db_connection.row_factory = sqlite3.Row
                logger.info(f"Connected to database: {self.db_path}")
            else:
                logger.error(f"Database not found: {self.db_path}")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
    
    async def _index_database_content(self):
        """Index database content for RAG retrieval."""
        if not self.db_connection:
            return
        
        logger.info("Indexing database content for RAG...")
        
        try:
            cursor = self.db_connection.cursor()
            
            # Index float summaries
            cursor.execute("""
                SELECT float_id, wmo_number, deployment_date, current_status, 
                       deployment_latitude, deployment_longitude, metadata_text
                FROM floats 
                WHERE metadata_text IS NOT NULL
                LIMIT 500
            """)
            
            indexed_count = 0
            for row in cursor.fetchall():
                # Create document content
                content = f"Float {row['float_id']} (WMO {row['wmo_number']}): {row['metadata_text']} " \
                         f"Status: {row['current_status']}, Deployed: {row['deployment_date']}"
                
                # Generate embedding
                embedding = self.embedding_generator.generate_embedding(content)
                
                # Create RAG document
                document = RAGDocument(
                    id=f"float_{row['float_id']}",
                    content=content,
                    embedding=embedding,
                    metadata={
                        'type': 'float_summary',
                        'float_id': row['float_id'],
                        'wmo_number': row['wmo_number'],
                        'deployment_date': row['deployment_date'],
                        'status': row['current_status']
                    },
                    float_id=row['float_id']
                )
                
                # Add to vector database
                self.vector_db.add_document(document)
                indexed_count += 1
            
            logger.info(f"Indexed {indexed_count} documents for RAG")
            
        except Exception as e:
            logger.error(f"Failed to index database content: {e}")
    
    async def parse_natural_language_query(self, query: str) -> Tuple[str, List]:
        """Advanced NL2SQL using LLM with comprehensive prompt."""
        logger.info(f"🧠 Generating SQL for: '{query}'")
        
        try:
            # Build the advanced NL2SQL prompt
            nl2sql_prompt = build_nl2sql_prompt(query)
            
            # Generate SQL using Groq LLM
            if self.groq_client:
                response = await self.groq_client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {"role": "user", "content": nl2sql_prompt}
                    ],
                    max_tokens=500,
                    temperature=0.0  # Deterministic SQL generation
                )
                
                generated_sql = response.choices[0].message.content.strip()
                
                # Clean the SQL
                if "```sql" in generated_sql:
                    generated_sql = re.sub(r"```sql\n?", "", generated_sql)
                    generated_sql = re.sub(r"\n?```", "", generated_sql)
                
                generated_sql = generated_sql.rstrip(';')
                
                logger.info(f"✅ Generated SQL: {generated_sql}")
                return generated_sql, []
            
            else:
                # Fallback rule-based parser
                return self._fallback_sql_parser(query)
                
        except Exception as e:
            logger.error(f"❌ NL2SQL generation failed: {e}")
            return self._fallback_sql_parser(query)
    
    def _fallback_sql_parser(self, query: str) -> Tuple[str, List]:
        """Simple fallback SQL parser."""
        query_lower = query.lower()
        
        if 'float id' in query_lower or 'list floats' in query_lower:
            return "SELECT DISTINCT float_id, current_status FROM floats ORDER BY float_id LIMIT 15", []
        elif 'count' in query_lower and 'floats' in query_lower:
            return "SELECT COUNT(DISTINCT float_id) as total_floats FROM floats", []
        elif 'temperature' in query_lower and 'average' in query_lower:
            return "SELECT AVG(temperature) as avg_temperature FROM measurements WHERE temperature IS NOT NULL", []
        else:
            return "SELECT float_id, deployment_date, current_status FROM floats LIMIT 10", []
    
    def execute_query(self, sql_query: str, params: List) -> List[Dict]:
        """Execute SQL query against database."""
        if not self.db_connection:
            return [{"error": "No database connection"}]
        
        try:
            cursor = self.db_connection.cursor()
            cursor.execute(sql_query, params)
            
            # Convert to dict list
            results = []
            for row in cursor.fetchall():
                results.append(dict(row))
            
            logger.info(f"📊 SQL executed successfully: {len(results)} records")
            return results
            
        except Exception as e:
            logger.error(f"❌ SQL execution failed: {e}")
            return [{"error": str(e)}]
    
    async def process_ai_query(self, user_query: str, db_results: List[Dict], session_id: Optional[str] = None) -> str:
        """Process query with enhanced RAG and conversation memory."""
        start_time = time.time()
        self.system_stats['total_queries'] += 1
        
        try:
            # Generate query embedding for RAG search
            query_embedding = self.embedding_generator.generate_embedding(user_query)
            
            # Search for relevant documents
            similar_docs = self.vector_db.search(query_embedding, k=3)
            self.system_stats['rag_queries'] += 1
            
            # Get conversation context
            conversation_context = self.memory_manager.get_relevant_context(user_query)
            
            # Build enhanced context for LLM
            context_parts = []
            
            # Add database results
            if db_results and len(db_results) > 0:
                # Limit database results to prevent token overflow
                limited_results = db_results[:10]  # Max 10 records
                context_parts.append("📊 Database Query Results:")
                context_parts.append(json.dumps(limited_results, indent=2, default=str))
            
            # Add RAG context
            if similar_docs:
                context_parts.append("🔍 Related Information:")
                for i, doc in enumerate(similar_docs[:2], 1):  # Max 2 docs
                    context_parts.append(f"{i}. {doc.content[:200]}...")
            
            # Add conversation context
            if conversation_context:
                context_parts.append("💬 Recent Conversation:")
                for turn in conversation_context[-2:]:  # Last 2 turns
                    context_parts.append(f"Q: {turn.user_query[:100]}...")
                    context_parts.append(f"A: {turn.ai_response[:100]}...")
            
            # Generate AI response
            if self.groq_client and context_parts:
                response = await self._generate_ai_response(user_query, "\n\n".join(context_parts))
            else:
                response = self._generate_fallback_response(user_query, db_results)
                self.system_stats['fallback_responses'] += 1
            
            # Calculate confidence based on context quality
            confidence = self._calculate_response_confidence(db_results, similar_docs, conversation_context)
            
            # Add to conversation memory
            turn = ConversationTurn(
                user_query=user_query,
                ai_response=response,
                sql_generated=None,  # Would be set if we tracked SQL
                db_results_count=len(db_results) if db_results else 0,
                timestamp=datetime.now(),
                confidence_score=confidence
            )
            self.memory_manager.add_turn(turn)
            
            # Update statistics
            processing_time = time.time() - start_time
            self._update_stats(processing_time, confidence > 0.7)
            
            logger.info(f"✅ Query processed successfully: confidence={confidence:.2f}, time={processing_time:.2f}s")
            return response
            
        except Exception as e:
            logger.error(f"❌ AI query processing failed: {e}")
            self.system_stats['fallback_responses'] += 1
            return f"I encountered an error processing your query: {str(e)}"
    
    async def _generate_ai_response(self, query: str, context: str) -> str:
        """Generate AI response using Groq with context."""
        try:
            system_prompt = """You are FloatChat, an expert AI assistant for oceanographic data from ARGO floats in the Indian Ocean. 

Your expertise includes:
- ARGO float operations and data interpretation
- Oceanographic measurements (temperature, salinity, pressure)
- Data quality assessment and scientific analysis
- Geographic and temporal data patterns

Guidelines:
- Provide accurate, scientific responses based on the provided data
- If data shows specific values, report them precisely
- Acknowledge data limitations when present
- Suggest follow-up analyses when appropriate
- Use clear, professional language
- If no relevant data is found, explain why and suggest alternatives

Remember: You have access to real oceanographic data. Be precise and scientific in your responses."""

            user_prompt = f"""User Query: {query}

Context and Data:
{context}

Please provide a comprehensive response based on the available data and context."""

            response = await self.groq_client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=800,
                temperature=0.1
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            return self._generate_fallback_response(query, [])
    
    def _generate_fallback_response(self, query: str, db_results: Optional[List[Dict]]) -> str:
        """Generate fallback response when LLM is unavailable."""
        query_lower = query.lower()
        
        if db_results and len(db_results) > 0:
            count = len(db_results)
            if 'float' in query_lower:
                return f"I found {count} ARGO floats matching your query. The data includes float IDs, deployment information, and operational status."
            elif 'temperature' in query_lower:
                return f"I found {count} temperature measurements in the database. The data includes temperature values, depths, and measurement locations."
            elif 'count' in query_lower:
                if db_results[0].get('total_floats'):
                    return f"Total number of ARGO floats in the database: {db_results[0]['total_floats']}"
                elif db_results[0].get('avg_temperature'):
                    return f"Average temperature across all measurements: {db_results[0]['avg_temperature']:.2f}°C"
                else:
                    return f"I found {count} records matching your query."
            else:
                return f"I found {count} records in the ARGO database matching your query."
        
        # No data responses
        if 'hello' in query_lower or 'hi' in query_lower:
            return "Hello! I'm FloatChat, your AI assistant for ARGO oceanographic data. I can help you explore temperature, salinity, and other measurements from ARGO floats in the Indian Ocean."
        elif 'what can you do' in query_lower:
            return "I can help you analyze ARGO float data including: finding floats by location or ID, analyzing temperature and salinity profiles, tracking float movements, and providing data quality assessments."
        else:
            return "I couldn't find specific data for your query. Please try asking about ARGO floats, temperature measurements, salinity data, or specific float IDs."
    
    def _calculate_response_confidence(self, db_results: List[Dict], similar_docs: List[RAGDocument], 
                                     conversation_context: List[ConversationTurn]) -> float:
        """Calculate confidence score for response."""
        score = 0.0
        
        # Database results boost confidence
        if db_results and len(db_results) > 0:
            score += 0.4
            if len(db_results) > 5:
                score += 0.1
        
        # RAG context boosts confidence
        if similar_docs:
            score += 0.3 * min(len(similar_docs) / 3, 1.0)
        
        # Conversation context provides continuity
        if conversation_context:
            avg_context_confidence = np.mean([t.confidence_score for t in conversation_context])
            score += 0.2 * avg_context_confidence
        
        return min(1.0, score)
    
    def _update_stats(self, processing_time: float, success: bool):
        """Update system statistics."""
        if success:
            self.system_stats['successful_queries'] += 1
        
        # Update average response time
        total = self.system_stats['total_queries']
        prev_avg = self.system_stats['avg_response_time']
        new_avg = (prev_avg * (total - 1) + processing_time) / total
        self.system_stats['avg_response_time'] = new_avg
        
        # Update NL2SQL success rate
        self.system_stats['nl2sql_success_rate'] = self.system_stats['successful_queries'] / total
    
    def get_system_stats(self) -> Dict:
        """Get comprehensive system statistics."""
        memory_stats = self.memory_manager.get_session_summary()
        vector_stats = self.vector_db.get_stats()
        
        return {
            'llm_provider': 'Groq (llama-3.1-8b-instant)' if self.groq_client else 'Fallback',
            'rag_enabled': True,
            'faiss_enabled': self.vector_db.index is not None,
            'vector_documents': vector_stats['total_documents'],
            'queries_processed': self.system_stats['total_queries'],
            'successful_queries': self.system_stats['successful_queries'],
            'rag_queries': self.system_stats['rag_queries'],
            'fallback_responses': self.system_stats['fallback_responses'],
            'avg_response_time': self.system_stats['avg_response_time'],
            'nl2sql_success_rate': self.system_stats['nl2sql_success_rate'],
            'conversation_turns': memory_stats['total_queries'],
            'avg_confidence': memory_stats['avg_confidence'],
            'vector_search_stats': vector_stats['search_stats']
        }
    
    async def close(self):
        """Clean up resources."""
        if self.db_connection:
            self.db_connection.close()
        logger.info("Enhanced FloatChat RAG system closed")

# Test function for the enhanced system
async def test_enhanced_rag():
    """Test the enhanced RAG system with comprehensive queries."""
    print("🌊 Testing Enhanced FAISS-Powered RAG System")
    print("=" * 60)
    
    # Initialize system
    system = EnhancedFloatChatRAG()
    
    # Wait for indexing to complete
    await asyncio.sleep(2)
    
    # Test queries
    test_queries = [
        "List all available float IDs",
        "How many total floats are in the database?",
        "What's the average temperature across all measurements?",
        "Tell me about ARGO floats near the equator",
        "Show me profiles for float 2901787",
        "Hello, what can you help me with?"
    ]
    
    print(f"\n📋 Running {len(test_queries)} test queries...")
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 Test {i}: {query}")
        print("-" * 50)
        
        try:
            # Generate SQL and execute
            sql, params = await system.parse_natural_language_query(query)
            db_results = system.execute_query(sql, params)
            
            # Process with AI
            response = await system.process_ai_query(query, db_results, f"test_session_{i}")
            
            print(f"✅ Response: {response[:200]}...")
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    # Show final statistics
    print(f"\n📊 FINAL SYSTEM STATISTICS")
    print("=" * 50)
    stats = system.get_system_stats()
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    await system.close()

if __name__ == "__main__":
    try:
        asyncio.run(test_enhanced_rag())
    except KeyboardInterrupt:
        print("\n⚠️ Test interrupted by user")
    except Exception as e:
        print(f"❌ Test failed: {e}")