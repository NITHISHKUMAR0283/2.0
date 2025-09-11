#!/usr/bin/env python3
"""
FloatChat Main - Enhanced LLM System with RAG and FAISS
Complete AI-powered system for oceanographic data analysis
Focuses on LLM, RAG, FAISS integration without UI components
"""

import sqlite3
import pandas as pd
import numpy as np
import asyncio
import time
import json
import os
import logging
import hashlib
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
import threading
from concurrent.futures import ThreadPoolExecutor
import traceback

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# =============================================================================
# ENHANCED CONFIGURATION SYSTEM
# =============================================================================

@dataclass
class FloatChatConfig:
    """Enhanced configuration for FloatChat LLM system"""
    db_path: str = "floatchat_indian_ocean_enhanced.db"
    groq_api_key: str = ""
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    vector_store_path: str = "data/vector_store"
    faiss_index_path: str = "data/faiss_index"
    max_conversation_memory: int = 100
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    llm_model: str = "llama-3.1-8b-instant"
    temperature: float = 0.1
    max_tokens: int = 2000
    enable_rag: bool = True
    enable_faiss: bool = True
    enable_memory: bool = True
    chunk_size: int = 1000
    chunk_overlap: int = 200

# =============================================================================
# ADVANCED CONVERSATION MEMORY SYSTEM
# =============================================================================

class ConversationMemory:
    """Advanced conversation memory with semantic understanding"""
    
    def __init__(self, session_id: str, max_memory: int = 100):
        self.session_id = session_id
        self.max_memory = max_memory
        self.messages = deque(maxlen=max_memory)
        self.concepts = defaultdict(int)
        self.entities = defaultdict(dict)
        self.query_patterns = []
        self.domain_expertise = defaultdict(float)
        self.last_updated = datetime.now()
    
    def add_interaction(self, query: str, response: str, context: Dict[str, Any]):
        """Add interaction to memory with context analysis"""
        interaction = {
            'timestamp': datetime.now(),
            'query': query,
            'response': response,
            'context': context,
            'query_type': self._classify_query(query),
            'entities': self._extract_entities(query),
            'confidence': context.get('confidence', 0.0)
        }
        
        self.messages.append(interaction)
        self._update_domain_expertise(query, response)
        self.last_updated = datetime.now()
    
    def _classify_query(self, query: str) -> str:
        """Classify query type for better context handling"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['how many', 'count', 'total', 'number of']):
            return 'count'
        elif any(word in query_lower for word in ['what', 'describe', 'explain']):
            return 'factual'
        elif any(word in query_lower for word in ['compare', 'difference', 'versus']):
            return 'comparative'
        elif any(word in query_lower for word in ['analyze', 'pattern', 'trend']):
            return 'analytical'
        elif any(word in query_lower for word in ['near', 'location', 'where']):
            return 'geospatial'
        else:
            return 'general'
    
    def _extract_entities(self, query: str) -> List[str]:
        """Extract oceanographic entities from query"""
        entities = []
        oceanographic_terms = [
            'temperature', 'salinity', 'pressure', 'depth', 'argo', 'float',
            'ocean', 'indian ocean', 'bay of bengal', 'arabian sea', 'equator',
            'profile', 'measurement', 'data', 'sea', 'water', 'marine'
        ]
        
        query_lower = query.lower()
        for term in oceanographic_terms:
            if term in query_lower:
                entities.append(term)
        
        return entities
    
    def _update_domain_expertise(self, query: str, response: str):
        """Update domain expertise based on interaction"""
        domains = {
            'temperature': ['temp', 'temperature', 'thermal', 'heat', 'cold'],
            'salinity': ['salt', 'salinity', 'saline', 'psu'],
            'depth': ['depth', 'deep', 'shallow', 'meter', 'm'],
            'geography': ['ocean', 'sea', 'bay', 'arabian', 'bengal', 'indian'],
            'instrumentation': ['argo', 'float', 'sensor', 'instrument', 'ctd'],
            'analysis': ['analyze', 'pattern', 'trend', 'correlation', 'statistics']
        }
        
        query_lower = query.lower()
        for domain, keywords in domains.items():
            if any(keyword in query_lower for keyword in keywords):
                self.domain_expertise[domain] += 0.1
    
    def get_relevant_context(self, current_query: str, max_context: int = 5) -> List[Dict]:
        """Get relevant conversation context for current query"""
        current_entities = set(self._extract_entities(current_query))
        current_type = self._classify_query(current_query)
        
        relevant_messages = []
        for msg in reversed(self.messages):
            if len(relevant_messages) >= max_context:
                break
                
            msg_entities = set(msg['entities'])
            entity_overlap = len(current_entities.intersection(msg_entities))
            type_match = msg['query_type'] == current_type
            
            relevance_score = entity_overlap * 0.5 + (1 if type_match else 0) * 0.3
            
            if relevance_score > 0.2:
                relevant_messages.append({
                    'query': msg['query'],
                    'response': msg['response'][:200] + '...' if len(msg['response']) > 200 else msg['response'],
                    'relevance': relevance_score,
                    'timestamp': msg['timestamp']
                })
        
        return sorted(relevant_messages, key=lambda x: x['relevance'], reverse=True)

# =============================================================================
# ENHANCED RAG SYSTEM WITH SEMANTIC SEARCH
# =============================================================================

class EnhancedRAGSystem:
    """Advanced RAG system with semantic search and FAISS integration"""
    
    def __init__(self, config: FloatChatConfig):
        self.config = config
        self.db_connection = sqlite3.connect(config.db_path, check_same_thread=False)
        self.embeddings_cache = {}
        self.semantic_index = {}
        self.faiss_index = None
        self.document_store = []
        
        self._initialize_rag_system()
    
    def _initialize_rag_system(self):
        """Initialize the RAG system with document processing"""
        try:
            # Create vector store directory
            os.makedirs(self.config.vector_store_path, exist_ok=True)
            os.makedirs(self.config.faiss_index_path, exist_ok=True)
            
            # Initialize FAISS if available
            if self.config.enable_faiss:
                self._initialize_faiss()
            
            # Process documents for RAG
            self._process_documents()
            
            logger.info("RAG system initialized successfully")
        except Exception as e:
            logger.error(f"RAG system initialization failed: {e}")
    
    def _initialize_faiss(self):
        """Initialize FAISS index for vector similarity search"""
        try:
            import faiss
            
            # Check if index exists
            index_path = os.path.join(self.config.faiss_index_path, "ocean_data.index")
            if os.path.exists(index_path):
                self.faiss_index = faiss.read_index(index_path)
                logger.info("Loaded existing FAISS index")
            else:
                # Create new FAISS index
                dimension = 384  # Dimension for all-MiniLM-L6-v2
                self.faiss_index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
                logger.info("Created new FAISS index")
                
        except ImportError:
            logger.warning("FAISS not available, using basic similarity search")
            self.config.enable_faiss = False
        except Exception as e:
            logger.error(f"FAISS initialization failed: {e}")
            self.config.enable_faiss = False
    
    def _process_documents(self):
        """Process oceanographic documents into chunks for RAG"""
        try:
            # Get document content from database
            documents = self._extract_database_documents()
            
            # Process each document
            for doc_id, content in documents.items():
                chunks = self._chunk_text(content, self.config.chunk_size, self.config.chunk_overlap)
                
                for i, chunk in enumerate(chunks):
                    doc_chunk = {
                        'id': f"{doc_id}_{i}",
                        'content': chunk,
                        'metadata': {
                            'source': doc_id,
                            'chunk_index': i,
                            'length': len(chunk)
                        }
                    }
                    self.document_store.append(doc_chunk)
            
            # Generate embeddings for all chunks
            self._generate_embeddings()
            
            logger.info(f"Processed {len(self.document_store)} document chunks for RAG")
            
        except Exception as e:
            logger.error(f"Document processing failed: {e}")
    
    def _extract_database_documents(self) -> Dict[str, str]:
        """Extract text documents from database for RAG"""
        documents = {}
        
        try:
            cursor = self.db_connection.cursor()
            
            # Extract metadata texts from floats
            cursor.execute("SELECT float_id, metadata_text FROM floats WHERE metadata_text IS NOT NULL")
            for row in cursor.fetchall():
                documents[f"float_{row[0]}"] = row[1]
            
            # Extract profile summaries
            cursor.execute("SELECT profile_id, profile_summary FROM profiles WHERE profile_summary IS NOT NULL LIMIT 1000")
            for row in cursor.fetchall():
                documents[f"profile_{row[0]}"] = row[1]
            
            # Extract parameter summaries from measurements
            cursor.execute("SELECT measurement_id, parameter_summary FROM measurements WHERE parameter_summary IS NOT NULL LIMIT 5000")
            for row in cursor.fetchall():
                documents[f"measurement_{row[0]}"] = row[1]
            
            return documents
            
        except Exception as e:
            logger.error(f"Database document extraction failed: {e}")
            return {}
    
    def _chunk_text(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """Split text into overlapping chunks"""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            
            # Try to break at sentence boundary
            if end < len(text):
                last_period = chunk.rfind('.')
                last_newline = chunk.rfind('\n')
                break_point = max(last_period, last_newline)
                
                if break_point > start + chunk_size // 2:  # At least half the chunk
                    chunk = text[start:start + break_point + 1]
                    end = start + break_point + 1
            
            chunks.append(chunk.strip())
            start = end - overlap
        
        return chunks
    
    def _generate_embeddings(self):
        """Generate embeddings for all document chunks"""
        try:
            # Mock embedding generation (replace with actual embedding model)
            for chunk in self.document_store:
                embedding = self._generate_mock_embedding(chunk['content'])
                chunk['embedding'] = embedding
                
                # Add to FAISS index if available
                if self.config.enable_faiss and self.faiss_index:
                    self.faiss_index.add(np.array([embedding], dtype=np.float32))
            
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
    
    def _generate_mock_embedding(self, text: str) -> List[float]:
        """Generate mock embeddings (replace with actual embedding model)"""
        # Simple hash-based mock embedding for demonstration
        hash_val = hash(text) % 1000000
        embedding = [float(hash_val % (i + 1)) / 1000 for i in range(384)]
        
        # Normalize for cosine similarity
        norm = sum(x*x for x in embedding) ** 0.5
        return [x / norm for x in embedding]
    
    def semantic_search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Perform semantic search across document chunks"""
        try:
            query_embedding = self._generate_mock_embedding(query)
            
            if self.config.enable_faiss and self.faiss_index:
                # Use FAISS for fast similarity search
                scores, indices = self.faiss_index.search(
                    np.array([query_embedding], dtype=np.float32), top_k
                )
                
                results = []
                for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
                    if idx < len(self.document_store):
                        chunk = self.document_store[idx]
                        results.append({
                            'content': chunk['content'],
                            'relevance_score': float(score),
                            'source': chunk['metadata']['source'],
                            'metadata': chunk['metadata']
                        })
                
                return results
            else:
                # Fallback to basic similarity
                return self._basic_similarity_search(query, query_embedding, top_k)
                
        except Exception as e:
            logger.error(f"Semantic search failed: {e}")
            return []
    
    def _basic_similarity_search(self, query: str, query_embedding: List[float], top_k: int) -> List[Dict]:
        """Basic cosine similarity search"""
        similarities = []
        
        for chunk in self.document_store:
            if 'embedding' in chunk:
                # Calculate cosine similarity
                dot_product = sum(a * b for a, b in zip(query_embedding, chunk['embedding']))
                similarities.append((dot_product, chunk))
        
        # Sort by similarity and return top k
        similarities.sort(key=lambda x: x[0], reverse=True)
        
        results = []
        for score, chunk in similarities[:top_k]:
            results.append({
                'content': chunk['content'],
                'relevance_score': score,
                'source': chunk['metadata']['source'],
                'metadata': chunk['metadata']
            })
        
        return results
    
    def get_context_for_query(self, query: str) -> List[Dict[str, Any]]:
        """Get relevant context for a query using RAG"""
        if not self.config.enable_rag:
            return []
        
        # Perform semantic search
        semantic_results = self.semantic_search(query, top_k=5)
        
        # Add keyword-based context
        keyword_results = self._keyword_based_context(query)
        
        # Combine and deduplicate results
        all_results = semantic_results + keyword_results
        
        # Remove duplicates based on source
        seen_sources = set()
        unique_results = []
        for result in all_results:
            if result['source'] not in seen_sources:
                unique_results.append(result)
                seen_sources.add(result['source'])
        
        return unique_results[:5]  # Return top 5 unique results
    
    def _keyword_based_context(self, query: str) -> List[Dict[str, Any]]:
        """Get context using keyword matching"""
        query_lower = query.lower()
        keywords = query_lower.split()
        
        relevant_chunks = []
        for chunk in self.document_store:
            content_lower = chunk['content'].lower()
            matches = sum(1 for keyword in keywords if keyword in content_lower)
            
            if matches > 0:
                relevance_score = matches / len(keywords)
                relevant_chunks.append({
                    'content': chunk['content'],
                    'relevance_score': relevance_score,
                    'source': chunk['metadata']['source'],
                    'metadata': chunk['metadata']
                })
        
        # Sort by relevance and return top results
        relevant_chunks.sort(key=lambda x: x['relevance_score'], reverse=True)
        return relevant_chunks[:3]

# =============================================================================
# ENHANCED LLM ENGINE WITH MULTI-PROVIDER SUPPORT
# =============================================================================

class EnhancedLLMEngine:
    """Enhanced LLM engine with RAG integration and robust error handling"""
    
    def __init__(self, config: FloatChatConfig):
        self.config = config
        self.rag_system = EnhancedRAGSystem(config)
        self.conversation_memories = {}
        self.providers = {
            'groq': config.groq_api_key,
            'openai': config.openai_api_key,
            'anthropic': config.anthropic_api_key
        }
        self.active_provider = 'groq'
        self.groq_client = self._initialize_groq_client()
    
    def _initialize_groq_client(self):
        """Initialize Groq client with enhanced error handling"""
        try:
            if not self.providers['groq']:
                return None
                
            from openai import AsyncOpenAI
            
            client = AsyncOpenAI(
                api_key=self.providers['groq'],
                base_url="https://api.groq.com/openai/v1",
                timeout=30.0,
                max_retries=3
            )
            
            logger.info("Groq LLM client initialized")
            return client
        except Exception as e:
            logger.error(f"Groq client initialization failed: {e}")
            return None
    
    def get_conversation_memory(self, session_id: str) -> ConversationMemory:
        """Get or create conversation memory for session"""
        if session_id not in self.conversation_memories:
            self.conversation_memories[session_id] = ConversationMemory(
                session_id, self.config.max_conversation_memory
            )
        return self.conversation_memories[session_id]
    
    async def process_query_with_rag(self, query: str, database_results: Optional[List[Dict]] = None, 
                                   session_id: str = "default") -> Dict[str, Any]:
        """Process query with RAG, conversation memory, and enhanced context"""
        start_time = time.time()
        
        try:
            # Get conversation memory
            memory = self.get_conversation_memory(session_id) if self.config.enable_memory else None
            conversation_context = memory.get_relevant_context(query) if memory else []
            
            # Get RAG context
            rag_context = self.rag_system.get_context_for_query(query) if self.config.enable_rag else []
            
            # Build comprehensive system prompt
            system_prompt = self._build_enhanced_system_prompt()
            
            # Build user prompt with all context
            user_prompt = self._build_comprehensive_user_prompt(
                query, database_results, conversation_context, rag_context
            )
            
            # Generate response
            if self.groq_client:
                response_content = await self._generate_groq_response(system_prompt, user_prompt)
            else:
                response_content = self._generate_fallback_response(query, database_results)
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Prepare result
            result = {
                'response': response_content,
                'provider': self.active_provider if self.groq_client else 'fallback',
                'processing_time': processing_time,
                'rag_context_used': len(rag_context),
                'conversation_context_used': len(conversation_context),
                'database_records': len(database_results) if database_results else 0
            }
            
            # Update conversation memory
            if memory and self.config.enable_memory:
                memory.add_interaction(query, response_content, {
                    'processing_time': processing_time,
                    'rag_context': len(rag_context),
                    'confidence': 0.9
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Query processing failed: {e}")
            return {
                'response': f"I encountered an error processing your query: {str(e)}",
                'provider': 'error',
                'processing_time': time.time() - start_time,
                'error': str(e)
            }
    
    def _build_enhanced_system_prompt(self) -> str:
        """Build comprehensive system prompt for all query categories"""
        return """You are FloatChat, the most advanced oceanographic AI assistant. You have access to comprehensive ARGO float data from the Indian Ocean and enhanced RAG capabilities.

🎯 QUERY CATEGORIES & HANDLING:
==============================

1. BASIC DATA RETRIEVAL (Category 1):
   - "List all available float IDs" → Show all float_id values
   - "Show deployment dates" → Display deployment_date fields
   - "WMO IDs" → Show wmo_number values
   - "First 10 profiles" → Show profile data with limits

2. FILTERING & CONDITIONAL (Category 2):
   - "Profiles for float ID X" → WHERE float_id = X
   - "Floats deployed after date" → WHERE deployment_date > date
   - "Temperature above 25°C" → WHERE temperature > 25
   - "Profile at coordinates" → WHERE lat/lon in range

3. AGGREGATION & GROUPING (Category 3):
   - "How many floats" → COUNT(DISTINCT float_id)
   - "Profile count per float" → GROUP BY float_id, COUNT(*)
   - "Average temperature" → AVG(temperature)
   - "Float with most profiles" → ORDER BY count DESC LIMIT 1

4. GEOSPATIAL & TIME-BASED (Category 4):
   - "Floats near equator" → WHERE latitude BETWEEN -5 AND 5
   - "Profiles in March 2023" → WHERE profile_date LIKE '2023-03%'
   - "Last seen date" → MAX(profile_date)
   - "Bounding box" → lat/lon BETWEEN ranges

5. COMPLEX & MULTI-STEP (Category 5):
   - Multiple conditions with subqueries
   - JOINs across tables
   - Advanced aggregations

6. EDGE CASES & AMBIGUOUS (Category 6):
   - "Weather" → "I analyze ocean data, not weather"
   - "Tell me about floats" → Ask for specific information
   - "Delete data" → "I cannot modify data"
   - "Hello" → Friendly response about capabilities

🔥 CORE PRINCIPLES:
==================
✅ Use ONLY actual data provided in context
✅ Never fabricate numbers, dates, or measurements
✅ For count queries: Use the count VALUE, not record count
✅ Ground all responses in provided database results
✅ Acknowledge limitations and uncertainty
✅ Use RAG context to enhance explanations

🧠 RAG INTEGRATION:
==================
✅ Use RAG context to provide detailed explanations
✅ Reference relevant scientific information from knowledge base
✅ Enhance responses with oceanographic context
✅ Cite sources when using RAG information

🗣️ CONVERSATION MEMORY:
=======================
✅ Reference previous queries when relevant
✅ Build on previous context appropriately
✅ Maintain conversation continuity
✅ Ask for clarification when needed"""

    def _build_comprehensive_user_prompt(self, query: str, database_results: Optional[List[Dict]] = None,
                                       conversation_context: List[Dict] = None, 
                                       rag_context: List[Dict] = None) -> str:
        """Build comprehensive user prompt with all available context"""
        prompt_parts = [f"User Query: {query}\n"]
        
        # Add database results
        if database_results and len(database_results) > 0:
            # Handle count queries specially
            is_count_query = (len(database_results) == 1 and 
                             any(key.startswith('total_') for key in database_results[0].keys()))
            
            if is_count_query:
                count_data = database_results[0]
                count_key = next((k for k in count_data.keys() if k.startswith('total_')), None)
                count_value = count_data[count_key] if count_key else 0
                
                prompt_parts.append(f"\n🔢 COUNT QUERY RESULT:")
                prompt_parts.append(f"Database returned: {count_data}")
                prompt_parts.append(f"ACTUAL COUNT: {count_value}")
                prompt_parts.append(f"🎯 MANDATORY: Report 'The database contains {count_value} items'\n")
            else:
                record_count = len(database_results)
                prompt_parts.append(f"\n📊 DATABASE RESULTS ({record_count} records):")
                
                # Show sample data
                for i, record in enumerate(database_results[:10]):
                    prompt_parts.append(f"Record {i+1}: {record}")
                
                if len(database_results) > 10:
                    prompt_parts.append(f"... and {len(database_results) - 10} more records")
        else:
            prompt_parts.append("\nNo database results found.")
        
        # Add RAG context
        if rag_context:
            prompt_parts.append(f"\n🧠 RELEVANT KNOWLEDGE (from RAG):")
            for ctx in rag_context[:3]:
                prompt_parts.append(f"- Source: {ctx['source']}")
                prompt_parts.append(f"  Content: {ctx['content'][:200]}...")
                prompt_parts.append(f"  Relevance: {ctx['relevance_score']:.2f}")
        
        # Add conversation context
        if conversation_context:
            prompt_parts.append(f"\n💬 CONVERSATION CONTEXT:")
            for ctx in conversation_context[:2]:
                prompt_parts.append(f"- Previous Q: {ctx['query']}")
                prompt_parts.append(f"  Previous A: {ctx['response'][:100]}...")
        
        return "\n".join(prompt_parts)
    
    async def _generate_groq_response(self, system_prompt: str, user_prompt: str) -> str:
        """Generate response using Groq API with retry logic"""
        for attempt in range(3):
            try:
                response = await self.groq_client.chat.completions.create(
                    model=self.config.llm_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    max_tokens=self.config.max_tokens,
                    temperature=self.config.temperature
                )
                
                return response.choices[0].message.content
                
            except Exception as e:
                logger.warning(f"Groq API attempt {attempt + 1} failed: {e}")
                if attempt == 2:  # Last attempt
                    raise e
                await asyncio.sleep(1 * (attempt + 1))  # Exponential backoff
        
        return "Error: Failed to generate response after multiple attempts"
    
    def _generate_fallback_response(self, query: str, database_results: Optional[List[Dict]] = None) -> str:
        """Generate intelligent fallback response when LLM is unavailable"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['hello', 'hi', 'hey']):
            return "Hello! I'm FloatChat. I can help analyze ARGO float oceanographic data. Try asking about temperature, salinity, depth, or float locations!"
        
        if any(word in query_lower for word in ['count', 'how many', 'total']):
            if database_results and len(database_results) == 1:
                result = database_results[0]
                if 'total_floats' in result:
                    return f"The database contains {result['total_floats']} ARGO floats."
                elif 'total_profiles' in result:
                    return f"The database contains {result['total_profiles']} profiles."
                elif 'total_measurements' in result:
                    return f"The database contains {result['total_measurements']:,} measurements."
            elif database_results:
                return f"I found {len(database_results)} records in the database."
        
        if database_results and len(database_results) > 0:
            return f"I found {len(database_results)} records in the database. The data includes fields like {', '.join(database_results[0].keys())}. Enhanced AI analysis is temporarily unavailable."
        else:
            return "No data found for your query. Please try different search terms."

# =============================================================================
# MAIN FLOATCHAT SYSTEM CLASS
# =============================================================================

class FloatChatSystem:
    """Main FloatChat system with enhanced LLM, RAG, and FAISS capabilities"""
    
    def __init__(self, config: Optional[FloatChatConfig] = None):
        self.config = config or FloatChatConfig()
        self._load_configuration()
        
        # Initialize database connection
        self.db_connection = sqlite3.connect(self.config.db_path, check_same_thread=False)
        
        # Initialize enhanced LLM engine with RAG
        self.llm_engine = EnhancedLLMEngine(self.config)
        
        # Performance tracking
        self.performance_stats = {
            'queries_processed': 0,
            'total_processing_time': 0.0,
            'rag_queries': 0,
            'fallback_responses': 0,
            'start_time': time.time()
        }
        
        logger.info("FloatChat system initialized with enhanced LLM capabilities")
    
    def _load_configuration(self):
        """Load configuration from environment and files"""
        # Load from environment
        self.config.groq_api_key = os.getenv('GROQ_API_KEY', self.config.groq_api_key)
        self.config.openai_api_key = os.getenv('OPENAI_API_KEY', self.config.openai_api_key)
        
        # Load from config file if available
        config_file = Path("config.json")
        if config_file.exists():
            try:
                with open(config_file) as f:
                    config_data = json.load(f)
                    for key, value in config_data.items():
                        if hasattr(self.config, key):
                            setattr(self.config, key, value)
            except Exception as e:
                logger.warning(f"Failed to load config file: {e}")
    
    def parse_natural_language_query(self, query: str) -> Tuple[str, List]:
        """Enhanced natural language to SQL parser"""
        query_lower = query.lower()
        
        # Category 1: Basic Data Retrieval
        if any(phrase in query_lower for phrase in ['list all floats', 'show all floats', 'float ids', 'float id']):
            sql = """
            SELECT DISTINCT f.float_id, f.wmo_number, f.deployment_date, 
                   f.deployment_latitude, f.deployment_longitude, f.current_status,
                   COUNT(p.profile_id) as profile_count
            FROM floats f 
            LEFT JOIN profiles p ON f.float_id = p.float_id
            GROUP BY f.float_id, f.wmo_number, f.deployment_date, f.deployment_latitude, f.deployment_longitude, f.current_status
            ORDER BY f.deployment_date DESC
            """
            return sql, []
        
        # Category 2: Filtering & Conditional
        elif any(phrase in query_lower for phrase in ['profiles for float', 'float id']):
            # Extract float ID
            import re
            float_match = re.search(r'(\d{7})', query)
            if float_match:
                float_id = float_match.group(1)
                sql = """
                SELECT p.profile_id, p.float_id, p.cycle_number, p.profile_date,
                       p.latitude, p.longitude, p.max_pressure
                FROM profiles p
                WHERE p.float_id = ?
                ORDER BY p.cycle_number
                """
                return sql, [float_id]
        
        # Category 3: Aggregation & Grouping
        elif any(phrase in query_lower for phrase in ['profile count for each float', 'total profile count']):
            sql = """
            SELECT f.float_id, COUNT(p.profile_id) as profile_count
            FROM floats f 
            LEFT JOIN profiles p ON f.float_id = p.float_id
            GROUP BY f.float_id
            ORDER BY profile_count DESC, f.float_id
            """
            return sql, []
        
        elif any(phrase in query_lower for phrase in ['how many floats', 'total floats', 'count floats']):
            sql = "SELECT COUNT(DISTINCT float_id) as total_floats FROM floats"
            return sql, []
        
        # Category 4: Geospatial & Time-based
        elif any(phrase in query_lower for phrase in ['near equator', 'equator']):
            sql = """
            SELECT f.float_id, f.deployment_latitude, f.deployment_longitude, 
                   f.deployment_date, COUNT(p.profile_id) as profile_count
            FROM floats f 
            LEFT JOIN profiles p ON f.float_id = p.float_id
            WHERE f.deployment_latitude BETWEEN -5 AND 5
            GROUP BY f.float_id, f.deployment_latitude, f.deployment_longitude, f.deployment_date
            ORDER BY ABS(f.deployment_latitude)
            """
            return sql, []
        
        # Default query
        else:
            sql = """
            SELECT f.float_id, f.deployment_latitude, f.deployment_longitude,
                   f.deployment_date, COUNT(p.profile_id) as profile_count,
                   AVG(m.temperature) as avg_temp, AVG(m.salinity) as avg_salinity
            FROM floats f 
            LEFT JOIN profiles p ON f.float_id = p.float_id
            LEFT JOIN measurements m ON p.profile_id = m.profile_id
            WHERE f.deployment_latitude IS NOT NULL AND f.deployment_longitude IS NOT NULL
            GROUP BY f.float_id, f.deployment_latitude, f.deployment_longitude, f.deployment_date
            ORDER BY f.deployment_date DESC
            LIMIT 20
            """
            return sql, []
    
    def execute_query(self, sql: str, params: Optional[List] = None) -> List[Dict]:
        """Execute database query with enhanced error handling"""
        try:
            cursor = self.db_connection.cursor()
            cursor.row_factory = sqlite3.Row
            
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            
            results = [dict(row) for row in cursor.fetchall()]
            return results
            
        except Exception as e:
            logger.error(f"Database query failed: {e}")
            return [{"error": f"Database query failed: {str(e)}"}]
    
    async def process_ai_query(self, query: str, context_data: Optional[List[Dict]] = None, 
                              session_id: str = "default") -> str:
        """Process query with enhanced LLM capabilities"""
        start_time = time.time()
        
        try:
            # Update stats
            self.performance_stats['queries_processed'] += 1
            
            # Use enhanced LLM engine with RAG
            result = await self.llm_engine.process_query_with_rag(query, context_data, session_id)
            
            # Update performance stats
            processing_time = time.time() - start_time
            self.performance_stats['total_processing_time'] += processing_time
            
            if result['provider'] == 'groq':
                self.performance_stats['rag_queries'] += 1
            else:
                self.performance_stats['fallback_responses'] += 1
            
            return result['response']
            
        except Exception as e:
            logger.error(f"AI query processing failed: {e}")
            return f"I encountered an error processing your query: {str(e)}"
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get enhanced system statistics"""
        uptime = time.time() - self.performance_stats['start_time']
        avg_processing_time = (self.performance_stats['total_processing_time'] / 
                              max(self.performance_stats['queries_processed'], 1))
        
        return {
            'queries_processed': self.performance_stats['queries_processed'],
            'rag_queries': self.performance_stats['rag_queries'],
            'fallback_responses': self.performance_stats['fallback_responses'],
            'avg_processing_time': avg_processing_time,
            'uptime_seconds': uptime,
            'rag_enabled': self.config.enable_rag,
            'faiss_enabled': self.config.enable_faiss,
            'memory_enabled': self.config.enable_memory,
            'llm_provider': 'groq' if self.llm_engine.groq_client else 'fallback',
            'vector_documents': len(self.llm_engine.rag_system.document_store)
        }

# =============================================================================
# USAGE EXAMPLES AND TESTING
# =============================================================================

async def test_enhanced_system():
    """Test the enhanced FloatChat system"""
    print("🧪 Testing Enhanced FloatChat System with RAG and FAISS")
    print("=" * 60)
    
    # Initialize system
    config = FloatChatConfig()
    config.groq_api_key = os.getenv('GROQ_API_KEY', '')
    system = FloatChatSystem(config)
    
    # Test queries covering all categories
    test_queries = [
        # Category 1: Basic Data Retrieval
        "List all available float IDs",
        "Show me the first 10 profiles",
        
        # Category 2: Filtering & Conditional
        "Show me profiles for float 2902746",
        "Find floats deployed after 2020",
        
        # Category 3: Aggregation & Grouping  
        "How many total floats are in the database?",
        "Can you give me the total profile count for each float?",
        
        # Category 4: Geospatial & Time-based
        "Show me floats near the equator",
        
        # Category 5: Complex queries
        "Which float has the most profiles and what's the count?",
        
        # Category 6: Edge cases
        "Hello, what can you help me with?",
        "Tell me about ARGO floats in general"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 Test {i}: {query}")
        print("-" * 50)
        
        try:
            # Parse query and get data
            sql, params = system.parse_natural_language_query(query)
            data = system.execute_query(sql, params)
            
            # Process with AI
            response = await system.process_ai_query(query, data)
            
            print(f"Database: Found {len(data)} records")
            print(f"AI Response: {response[:200]}...")
            
        except Exception as e:
            print(f"Error: {e}")
    
    # Show system stats
    print("\n📊 System Statistics:")
    print("=" * 30)
    stats = system.get_system_stats()
    for key, value in stats.items():
        print(f"{key}: {value}")

if __name__ == "__main__":
    # Run tests
    asyncio.run(test_enhanced_system())