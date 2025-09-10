"""
🌊 FloatChat - Production-Grade Vector Store with FAISS
Advanced semantic search and similarity matching for oceanographic data
"""

import os
import json
import pickle
import logging
from typing import List, Dict, Any, Optional, Tuple, Union
from datetime import datetime, timedelta
import numpy as np
import sqlite3
from pathlib import Path

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False

from ..embeddings.advanced_embeddings import AdvancedEmbeddingsProcessor

class ProductionVectorStore:
    """
    Production-grade vector store with FAISS backend for semantic search
    Supports:
    - Multi-modal embeddings (text, numerical, spatial, temporal)
    - Incremental indexing
    - Persistent storage
    - Semantic similarity search
    - Metadata filtering
    - Performance optimization
    """
    
    def __init__(self, 
                 db_path: str,
                 vector_dim: int = 768,
                 index_type: str = "IVF",
                 n_clusters: int = 100,
                 similarity_threshold: float = 0.7,
                 enable_gpu: bool = False):
        """
        Initialize production vector store
        
        Args:
            db_path: Path to SQLite database
            vector_dim: Dimension of embedding vectors
            index_type: FAISS index type (IVF, HNSW, Flat)
            n_clusters: Number of clusters for IVF index
            similarity_threshold: Minimum similarity score for matches
            enable_gpu: Enable GPU acceleration if available
        """
        self.db_path = db_path
        self.vector_dim = vector_dim
        self.index_type = index_type
        self.n_clusters = n_clusters
        self.similarity_threshold = similarity_threshold
        self.enable_gpu = enable_gpu
        
        # Initialize components
        self.embeddings_processor = AdvancedEmbeddingsProcessor()
        self.index = None
        self.metadata = []
        self.document_embeddings = {}
        
        # Storage paths
        self.vector_store_dir = Path("data/vector_store")
        self.vector_store_dir.mkdir(parents=True, exist_ok=True)
        
        self.index_path = self.vector_store_dir / f"faiss_index_{index_type}.bin"
        self.metadata_path = self.vector_store_dir / "metadata.pkl"
        self.embeddings_path = self.vector_store_dir / "document_embeddings.pkl"
        
        # Performance tracking
        self.search_stats = {
            'total_searches': 0,
            'cache_hits': 0,
            'avg_search_time': 0.0,
            'last_updated': datetime.now()
        }
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
        # Initialize or load existing index
        self._initialize_index()
    
    def _initialize_index(self):
        """Initialize FAISS index with optimal configuration"""
        if not FAISS_AVAILABLE:
            self.logger.warning("FAISS not available - using fallback similarity search")
            return
        
        try:
            # Try to load existing index
            if self.index_path.exists() and self.metadata_path.exists():
                self._load_index()
                self.logger.info(f"Loaded existing vector index with {self.index.ntotal} vectors")
            else:
                # Create new index
                self._create_new_index()
                self.logger.info(f"Created new {self.index_type} vector index")
                
        except Exception as e:
            self.logger.error(f"Failed to initialize FAISS index: {e}")
            self._create_fallback_index()
    
    def _create_new_index(self):
        """Create new FAISS index based on configuration"""
        if self.index_type == "IVF":
            # IndexIVFFlat for large-scale similarity search
            quantizer = faiss.IndexFlatL2(self.vector_dim)
            self.index = faiss.IndexIVFFlat(quantizer, self.vector_dim, self.n_clusters)
            
        elif self.index_type == "HNSW":
            # IndexHNSWFlat for fast approximate search
            self.index = faiss.IndexHNSWFlat(self.vector_dim, 32)
            self.index.hnsw.efConstruction = 200
            self.index.hnsw.efSearch = 50
            
        elif self.index_type == "Flat":
            # IndexFlatL2 for exact search (smaller datasets)
            self.index = faiss.IndexFlatL2(self.vector_dim)
            
        else:
            raise ValueError(f"Unsupported index type: {self.index_type}")
        
        # Enable GPU if requested and available
        if self.enable_gpu and faiss.get_num_gpus() > 0:
            self.index = faiss.index_cpu_to_gpu(faiss.StandardGpuResources(), 0, self.index)
            self.logger.info("Enabled GPU acceleration for FAISS index")
    
    def _create_fallback_index(self):
        """Create fallback index when FAISS is not available"""
        self.index = None
        self.logger.info("Using fallback similarity search (numpy-based)")
    
    def _load_index(self):
        """Load existing FAISS index and metadata"""
        try:
            # Load FAISS index
            self.index = faiss.read_index(str(self.index_path))
            
            # Load metadata
            with open(self.metadata_path, 'rb') as f:
                self.metadata = pickle.load(f)
            
            # Load document embeddings if available
            if self.embeddings_path.exists():
                with open(self.embeddings_path, 'rb') as f:
                    self.document_embeddings = pickle.load(f)
            
        except Exception as e:
            self.logger.error(f"Failed to load existing index: {e}")
            self._create_new_index()
    
    def _save_index(self):
        """Persist FAISS index and metadata to disk"""
        try:
            if self.index and FAISS_AVAILABLE:
                faiss.write_index(self.index, str(self.index_path))
            
            with open(self.metadata_path, 'wb') as f:
                pickle.dump(self.metadata, f)
            
            with open(self.embeddings_path, 'wb') as f:
                pickle.dump(self.document_embeddings, f)
                
            self.logger.info("Successfully saved vector index and metadata")
            
        except Exception as e:
            self.logger.error(f"Failed to save index: {e}")
    
    def build_index_from_database(self, 
                                table_name: str = "measurements",
                                batch_size: int = 1000,
                                force_rebuild: bool = False) -> Dict[str, Any]:
        """
        Build vector index from database records
        
        Args:
            table_name: Database table to index
            batch_size: Number of records to process at once
            force_rebuild: Force rebuild even if index exists
            
        Returns:
            Dictionary with build statistics
        """
        start_time = datetime.now()
        
        if not force_rebuild and self.index and self.index.ntotal > 0:
            return {
                'status': 'skipped',
                'reason': 'Index already exists',
                'total_vectors': self.index.ntotal,
                'build_time': 0
            }
        
        try:
            # Connect to database
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            
            # Get total record count
            cursor = conn.cursor()
            cursor.execute(f"SELECT COUNT(*) as total FROM {table_name}")
            total_records = cursor.fetchone()['total']
            
            self.logger.info(f"Building vector index for {total_records} records")
            
            # Process records in batches
            vectors = []
            metadata_batch = []
            processed_count = 0
            
            offset = 0
            while offset < total_records:
                # Fetch batch
                cursor.execute(f"""
                    SELECT * FROM {table_name} 
                    ORDER BY id LIMIT {batch_size} OFFSET {offset}
                """)
                
                batch = cursor.fetchall()
                if not batch:
                    break
                
                # Process batch embeddings
                for record in batch:
                    try:
                        # Create document for embedding
                        doc_data = {
                            'id': record['id'],
                            'platform_number': record.get('platform_number', ''),
                            'cycle_number': record.get('cycle_number', 0),
                            'latitude': record.get('latitude', 0.0),
                            'longitude': record.get('longitude', 0.0),
                            'date': record.get('date', ''),
                            'pres': record.get('pres', 0.0),
                            'temp': record.get('temp', 0.0),
                            'psal': record.get('psal', 0.0),
                            'profile_description': f"Oceanographic measurement from float {record.get('platform_number', 'unknown')} at depth {record.get('pres', 0)}m"
                        }
                        
                        # Generate multi-modal embedding
                        embedding = self.embeddings_processor.generate_embedding(doc_data)
                        
                        if embedding is not None and len(embedding) == self.vector_dim:
                            vectors.append(embedding)
                            metadata_batch.append({
                                'id': record['id'],
                                'platform_number': record.get('platform_number', ''),
                                'cycle_number': record.get('cycle_number', 0),
                                'latitude': record.get('latitude', 0.0),
                                'longitude': record.get('longitude', 0.0),
                                'date': record.get('date', ''),
                                'pres': record.get('pres', 0.0),
                                'temp': record.get('temp', 0.0),
                                'psal': record.get('psal', 0.0),
                                'embedding_timestamp': datetime.now().isoformat()
                            })
                            processed_count += 1
                        
                    except Exception as e:
                        self.logger.warning(f"Failed to process record {record.get('id', 'unknown')}: {e}")
                        continue
                
                offset += batch_size
                
                # Progress logging
                if processed_count % 10000 == 0:
                    self.logger.info(f"Processed {processed_count} records...")
            
            conn.close()
            
            # Convert to numpy array
            if vectors:
                vectors_array = np.array(vectors, dtype=np.float32)
                
                # Add vectors to index
                if FAISS_AVAILABLE and self.index:
                    # Train index if necessary (IVF index)
                    if self.index_type == "IVF" and not self.index.is_trained:
                        self.logger.info("Training IVF index...")
                        self.index.train(vectors_array)
                    
                    # Add vectors
                    self.index.add(vectors_array)
                    self.metadata.extend(metadata_batch)
                    
                    # Save index
                    self._save_index()
                    
                else:
                    # Fallback storage
                    self.document_embeddings['vectors'] = vectors_array
                    self.metadata = metadata_batch
                    self._save_index()
            
            build_time = (datetime.now() - start_time).total_seconds()
            
            return {
                'status': 'success',
                'total_records': total_records,
                'processed_records': processed_count,
                'indexed_vectors': len(vectors),
                'build_time': build_time,
                'vectors_per_second': processed_count / build_time if build_time > 0 else 0
            }
            
        except Exception as e:
            self.logger.error(f"Failed to build index from database: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'build_time': (datetime.now() - start_time).total_seconds()
            }
    
    def semantic_search(self, 
                       query: str,
                       k: int = 10,
                       similarity_threshold: Optional[float] = None,
                       metadata_filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Perform semantic similarity search
        
        Args:
            query: Natural language query
            k: Number of results to return
            similarity_threshold: Minimum similarity score
            metadata_filters: Filters to apply (e.g., {'platform_number': '1901393'})
            
        Returns:
            List of matching documents with similarity scores
        """
        search_start = datetime.now()
        
        try:
            # Generate query embedding
            query_data = {
                'profile_description': query,
                'temp': 0.0,  # Default values for numerical features
                'psal': 0.0,
                'pres': 0.0,
                'latitude': 0.0,
                'longitude': 0.0,
                'date': datetime.now().isoformat()
            }
            
            query_embedding = self.embeddings_processor.generate_embedding(query_data)
            
            if query_embedding is None:
                return []
            
            # Perform search
            results = self._vector_search(query_embedding, k * 2)  # Get more results for filtering
            
            # Apply similarity threshold
            threshold = similarity_threshold or self.similarity_threshold
            filtered_results = [r for r in results if r['similarity'] >= threshold]
            
            # Apply metadata filters
            if metadata_filters:
                filtered_results = self._apply_metadata_filters(filtered_results, metadata_filters)
            
            # Limit results
            final_results = filtered_results[:k]
            
            # Update search statistics
            search_time = (datetime.now() - search_start).total_seconds()
            self.search_stats['total_searches'] += 1
            self.search_stats['avg_search_time'] = (
                (self.search_stats['avg_search_time'] * (self.search_stats['total_searches'] - 1) + search_time)
                / self.search_stats['total_searches']
            )
            
            return final_results
            
        except Exception as e:
            self.logger.error(f"Semantic search failed: {e}")
            return []
    
    def _vector_search(self, query_embedding: np.ndarray, k: int) -> List[Dict[str, Any]]:
        """Perform vector similarity search using FAISS or fallback method"""
        query_vector = np.array([query_embedding], dtype=np.float32)
        
        if FAISS_AVAILABLE and self.index and self.index.ntotal > 0:
            # FAISS search
            distances, indices = self.index.search(query_vector, min(k, self.index.ntotal))
            
            results = []
            for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
                if idx >= 0 and idx < len(self.metadata):
                    # Convert L2 distance to cosine similarity approximation
                    similarity = max(0.0, 1.0 - (distance / 2.0))
                    
                    result = self.metadata[idx].copy()
                    result['similarity'] = float(similarity)
                    result['rank'] = i + 1
                    results.append(result)
            
            return results
        
        elif 'vectors' in self.document_embeddings:
            # Fallback numpy search
            vectors = self.document_embeddings['vectors']
            
            # Compute cosine similarities
            similarities = np.dot(vectors, query_vector.T).flatten()
            norms = np.linalg.norm(vectors, axis=1) * np.linalg.norm(query_vector)
            similarities = similarities / (norms + 1e-8)
            
            # Get top-k results
            top_indices = np.argsort(similarities)[::-1][:k]
            
            results = []
            for i, idx in enumerate(top_indices):
                if idx < len(self.metadata):
                    result = self.metadata[idx].copy()
                    result['similarity'] = float(similarities[idx])
                    result['rank'] = i + 1
                    results.append(result)
            
            return results
        
        return []
    
    def _apply_metadata_filters(self, results: List[Dict[str, Any]], 
                               filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Apply metadata filters to search results"""
        filtered_results = []
        
        for result in results:
            match = True
            for key, value in filters.items():
                if key not in result:
                    match = False
                    break
                
                if isinstance(value, (list, tuple)):
                    if result[key] not in value:
                        match = False
                        break
                elif isinstance(value, dict):
                    # Range filter: {'min': 10, 'max': 100}
                    if 'min' in value and result[key] < value['min']:
                        match = False
                        break
                    if 'max' in value and result[key] > value['max']:
                        match = False
                        break
                else:
                    if result[key] != value:
                        match = False
                        break
            
            if match:
                filtered_results.append(result)
        
        return filtered_results
    
    def get_similar_documents(self, doc_id: int, k: int = 5) -> List[Dict[str, Any]]:
        """Find documents similar to a given document ID"""
        # Find the document in metadata
        doc_metadata = None
        doc_index = None
        
        for i, metadata in enumerate(self.metadata):
            if metadata.get('id') == doc_id:
                doc_metadata = metadata
                doc_index = i
                break
        
        if doc_metadata is None:
            return []
        
        if FAISS_AVAILABLE and self.index and self.index.ntotal > 0:
            # Get the document's vector from the index
            try:
                # Reconstruct vector (if index supports it) or use stored embedding
                doc_vector = self.index.reconstruct(doc_index)
                doc_vector = np.array([doc_vector], dtype=np.float32)
                
                # Search for similar vectors
                distances, indices = self.index.search(doc_vector, k + 1)  # +1 to exclude self
                
                results = []
                for distance, idx in zip(distances[0], indices[0]):
                    if idx != doc_index and idx >= 0 and idx < len(self.metadata):
                        similarity = max(0.0, 1.0 - (distance / 2.0))
                        result = self.metadata[idx].copy()
                        result['similarity'] = float(similarity)
                        results.append(result)
                
                return results[:k]
                
            except Exception as e:
                self.logger.warning(f"Failed to find similar documents: {e}")
                return []
        
        return []
    
    def get_index_stats(self) -> Dict[str, Any]:
        """Get comprehensive statistics about the vector index"""
        stats = {
            'index_type': self.index_type,
            'vector_dimension': self.vector_dim,
            'total_vectors': 0,
            'metadata_entries': len(self.metadata),
            'index_file_exists': self.index_path.exists(),
            'index_size_mb': 0,
            'search_stats': self.search_stats.copy(),
            'faiss_available': FAISS_AVAILABLE,
            'gpu_enabled': self.enable_gpu and faiss.get_num_gpus() > 0 if FAISS_AVAILABLE else False,
            'last_updated': datetime.now().isoformat()
        }
        
        if FAISS_AVAILABLE and self.index:
            stats['total_vectors'] = self.index.ntotal
            stats['is_trained'] = getattr(self.index, 'is_trained', True)
        
        if self.index_path.exists():
            stats['index_size_mb'] = self.index_path.stat().st_size / (1024 * 1024)
        
        return stats
    
    def update_document(self, doc_id: int, updated_data: Dict[str, Any]) -> bool:
        """Update a document in the vector store"""
        # Find and update metadata
        updated = False
        for metadata in self.metadata:
            if metadata.get('id') == doc_id:
                metadata.update(updated_data)
                metadata['embedding_timestamp'] = datetime.now().isoformat()
                updated = True
                break
        
        if updated:
            # Note: For full update, we'd need to regenerate embeddings and update vectors
            # This is a simplified version that only updates metadata
            self._save_index()
            return True
        
        return False
    
    def delete_document(self, doc_id: int) -> bool:
        """Remove a document from the vector store"""
        # Note: FAISS doesn't support direct deletion
        # In production, you'd need to rebuild the index periodically
        # This implementation only removes from metadata
        
        original_count = len(self.metadata)
        self.metadata = [m for m in self.metadata if m.get('id') != doc_id]
        
        if len(self.metadata) < original_count:
            self._save_index()
            self.logger.info(f"Marked document {doc_id} for deletion (requires index rebuild)")
            return True
        
        return False
    
    def optimize_index(self) -> Dict[str, Any]:
        """Optimize the vector index for better performance"""
        start_time = datetime.now()
        
        try:
            if not FAISS_AVAILABLE or not self.index:
                return {'status': 'skipped', 'reason': 'FAISS not available'}
            
            original_total = self.index.ntotal
            
            # For IVF index, adjust search parameters based on data size
            if self.index_type == "IVF":
                # Adjust nprobe based on index size
                if hasattr(self.index, 'nprobe'):
                    optimal_nprobe = min(32, max(1, self.index.nlist // 10))
                    self.index.nprobe = optimal_nprobe
            
            # Save optimized index
            self._save_index()
            
            optimization_time = (datetime.now() - start_time).total_seconds()
            
            return {
                'status': 'success',
                'original_vectors': original_total,
                'optimization_time': optimization_time,
                'index_type': self.index_type
            }
            
        except Exception as e:
            self.logger.error(f"Index optimization failed: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'optimization_time': (datetime.now() - start_time).total_seconds()
            }