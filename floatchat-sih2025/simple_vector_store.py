#!/usr/bin/env python3
"""
Simplified FAISS vector store for FloatChat.
Focus on practical functionality without complex optimizations.
"""

import numpy as np
import faiss
import pickle
import json
import logging
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class SearchResult:
    """Simple search result."""
    id: str
    score: float
    metadata: Dict[str, Any]

class SimpleFAISSStore:
    """Simplified FAISS vector store."""
    
    def __init__(self, dimension: int = 396):  # 384 (text) + 12 (numerical)
        self.dimension = dimension
        self.index = None
        self.id_to_idx = {}  # Map document IDs to FAISS indices
        self.idx_to_id = {}  # Map FAISS indices to document IDs
        self.metadata_store = {}  # Store metadata for each document
        self.next_idx = 0
        
        logger.info(f"SimpleFAISSStore initialized with dimension {dimension}")
    
    def initialize_index(self, index_type: str = "flat"):
        """Initialize FAISS index."""
        try:
            if index_type == "flat":
                # Simple flat index for exact search
                self.index = faiss.IndexFlatIP(self.dimension)  # Inner Product
                logger.info("Initialized Flat IP index for exact search")
            elif index_type == "ivf":
                # IVF index for faster approximate search
                quantizer = faiss.IndexFlatIP(self.dimension)
                nlist = 100  # Number of clusters
                self.index = faiss.IndexIVFFlat(quantizer, self.dimension, nlist)
                logger.info(f"Initialized IVF index with {nlist} clusters")
            else:
                raise ValueError(f"Unsupported index type: {index_type}")
            
            logger.info("FAISS index initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize FAISS index: {e}")
            return False
    
    def add_vectors(self, vectors: np.ndarray, ids: List[str], metadata: Optional[List[Dict]] = None) -> bool:
        """Add vectors to the index."""
        if self.index is None:
            logger.error("Index not initialized. Call initialize_index() first.")
            return False
        
        try:
            # Ensure vectors are the right shape
            if vectors.ndim == 1:
                vectors = vectors.reshape(1, -1)
            
            if vectors.shape[1] != self.dimension:
                logger.error(f"Vector dimension {vectors.shape[1]} doesn't match index dimension {self.dimension}")
                return False
            
            # Normalize vectors for cosine similarity (using Inner Product)
            norms = np.linalg.norm(vectors, axis=1, keepdims=True)
            norms[norms == 0] = 1  # Avoid division by zero
            normalized_vectors = vectors / norms
            
            # Train index if needed (for IVF)
            if hasattr(self.index, 'is_trained') and not self.index.is_trained:
                if normalized_vectors.shape[0] >= 100:  # Need enough training data
                    logger.info("Training FAISS index...")
                    self.index.train(normalized_vectors)
                    logger.info("FAISS index training completed")
                else:
                    logger.warning("Not enough vectors for training IVF index")
            
            # Add vectors to index
            start_idx = self.next_idx
            self.index.add(normalized_vectors.astype(np.float32))
            
            # Update mappings
            for i, doc_id in enumerate(ids):
                faiss_idx = start_idx + i
                self.id_to_idx[doc_id] = faiss_idx
                self.idx_to_id[faiss_idx] = doc_id
                
                # Store metadata
                if metadata and i < len(metadata):
                    self.metadata_store[doc_id] = metadata[i]
                else:
                    self.metadata_store[doc_id] = {}
            
            self.next_idx += len(vectors)
            logger.info(f"Added {len(vectors)} vectors to index. Total: {self.index.ntotal}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add vectors: {e}")
            return False
    
    def search(self, query_vector: np.ndarray, k: int = 5, filter_metadata: Optional[Dict] = None) -> List[SearchResult]:
        """Search for similar vectors."""
        if self.index is None:
            logger.error("Index not initialized")
            return []
        
        try:
            # Normalize query vector
            if query_vector.ndim == 1:
                query_vector = query_vector.reshape(1, -1)
            
            query_norm = np.linalg.norm(query_vector)
            if query_norm > 0:
                query_vector = query_vector / query_norm
            
            # Search
            scores, indices = self.index.search(query_vector.astype(np.float32), k)
            
            results = []
            for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
                if idx == -1:  # Invalid result
                    continue
                
                doc_id = self.idx_to_id.get(idx)
                if not doc_id:
                    continue
                
                metadata = self.metadata_store.get(doc_id, {})
                
                # Apply metadata filtering if specified
                if filter_metadata:
                    skip = False
                    for key, value in filter_metadata.items():
                        if key not in metadata or metadata[key] != value:
                            skip = True
                            break
                    if skip:
                        continue
                
                results.append(SearchResult(
                    id=doc_id,
                    score=float(score),
                    metadata=metadata
                ))
            
            logger.debug(f"Search returned {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    def save_index(self, path: str):
        """Save the index and metadata to disk."""
        try:
            path_obj = Path(path)
            path_obj.mkdir(parents=True, exist_ok=True)
            
            # Save FAISS index
            if self.index is not None:
                faiss.write_index(self.index, str(path_obj / "faiss.index"))
            
            # Save mappings and metadata
            data = {
                'dimension': self.dimension,
                'next_idx': self.next_idx,
                'id_to_idx': self.id_to_idx,
                'idx_to_id': self.idx_to_id,
                'metadata_store': self.metadata_store,
                'save_time': datetime.now().isoformat()
            }
            
            with open(path_obj / "metadata.pkl", 'wb') as f:
                pickle.dump(data, f)
            
            with open(path_obj / "info.json", 'w') as f:
                json.dump({
                    'dimension': self.dimension,
                    'total_vectors': self.index.ntotal if self.index else 0,
                    'save_time': data['save_time']
                }, f, indent=2)
            
            logger.info(f"Index saved to {path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save index: {e}")
            return False
    
    def load_index(self, path: str) -> bool:
        """Load index and metadata from disk."""
        try:
            path_obj = Path(path)
            
            # Load FAISS index
            index_file = path_obj / "faiss.index"
            if index_file.exists():
                self.index = faiss.read_index(str(index_file))
                logger.info(f"Loaded FAISS index with {self.index.ntotal} vectors")
            
            # Load metadata
            metadata_file = path_obj / "metadata.pkl"
            if metadata_file.exists():
                with open(metadata_file, 'rb') as f:
                    data = pickle.load(f)
                
                self.dimension = data['dimension']
                self.next_idx = data['next_idx']
                self.id_to_idx = data['id_to_idx']
                self.idx_to_id = data['idx_to_id']
                self.metadata_store = data['metadata_store']
                
                logger.info(f"Loaded metadata for {len(self.id_to_idx)} documents")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to load index: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get index statistics."""
        return {
            'dimension': self.dimension,
            'total_vectors': self.index.ntotal if self.index else 0,
            'total_documents': len(self.id_to_idx),
            'index_trained': self.index.is_trained if hasattr(self.index, 'is_trained') else True,
            'index_type': type(self.index).__name__ if self.index else None
        }
    
    def clear(self):
        """Clear all data."""
        self.index = None
        self.id_to_idx.clear()
        self.idx_to_id.clear()
        self.metadata_store.clear()
        self.next_idx = 0
        logger.info("Vector store cleared")

def test_vector_store():
    """Test the vector store."""
    print("Testing SimpleFAISSStore")
    print("=" * 30)
    
    # Initialize store
    store = SimpleFAISSStore(dimension=384)  # Standard sentence transformer dimension
    store.initialize_index("flat")
    
    # Create test vectors
    n_vectors = 10
    test_vectors = np.random.randn(n_vectors, 384).astype(np.float32)
    test_ids = [f"doc_{i}" for i in range(n_vectors)]
    test_metadata = [{'category': f'cat_{i%3}', 'value': i} for i in range(n_vectors)]
    
    # Add vectors
    success = store.add_vectors(test_vectors, test_ids, test_metadata)
    print(f"Added vectors: {success}")
    
    # Get stats
    stats = store.get_stats()
    print(f"Store stats: {stats}")
    
    # Search
    query_vector = test_vectors[0] + 0.1 * np.random.randn(384)  # Similar to first vector
    results = store.search(query_vector, k=3)
    
    print(f"\nSearch results:")
    for result in results:
        print(f"  ID: {result.id}, Score: {result.score:.3f}, Metadata: {result.metadata}")
    
    # Test save/load
    store.save_index("test_index")
    
    new_store = SimpleFAISSStore(dimension=384)
    new_store.load_index("test_index")
    new_stats = new_store.get_stats()
    print(f"\nLoaded store stats: {new_stats}")

if __name__ == "__main__":
    test_vector_store()