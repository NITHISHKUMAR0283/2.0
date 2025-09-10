#!/usr/bin/env python3
"""
Simplified embedding generator for FloatChat using basic sentence transformers.
Works without complex neural networks and focuses on practical functionality.
"""

import numpy as np
import logging
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
from dataclasses import dataclass
import hashlib

try:
    from sentence_transformers import SentenceTransformer
    from sklearn.preprocessing import StandardScaler
except ImportError as e:
    print(f"Missing dependencies: {e}")
    print("Install with: pip install sentence-transformers scikit-learn")
    raise

logger = logging.getLogger(__name__)

@dataclass
class SimpleEmbeddingData:
    """Simple container for oceanographic data to embed."""
    text: str  # Combined text description
    parameters: Dict[str, float]  # Numerical parameters
    spatial: Dict[str, float]  # Lat, lon, depth
    temporal: Dict[str, Any]  # Date/time info
    metadata: Dict[str, Any]  # Additional metadata

class SimpleEmbeddingGenerator:
    """Simplified embedding generator using sentence transformers."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize with a lightweight model."""
        self.model_name = model_name
        self.text_model = None
        self.scaler = StandardScaler()
        self.is_initialized = False
        
        logger.info(f"SimpleEmbeddingGenerator created with model: {model_name}")
    
    def initialize(self):
        """Initialize the embedding model."""
        try:
            logger.info("Loading sentence transformer model...")
            self.text_model = SentenceTransformer(self.model_name)
            self.is_initialized = True
            logger.info("Embedding generator initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize embedding generator: {e}")
            raise
    
    def create_text_description(self, data: SimpleEmbeddingData) -> str:
        """Create a comprehensive text description for embedding."""
        parts = []
        
        # Add main text
        if data.text:
            parts.append(data.text)
        
        # Add parameter information
        if data.parameters:
            param_parts = []
            for param, value in data.parameters.items():
                if value is not None:
                    param_parts.append(f"{param}: {value}")
            if param_parts:
                parts.append(f"Measurements: {', '.join(param_parts)}")
        
        # Add spatial information
        if data.spatial:
            spatial_parts = []
            if 'latitude' in data.spatial and data.spatial['latitude'] is not None:
                spatial_parts.append(f"latitude {data.spatial['latitude']:.2f}")
            if 'longitude' in data.spatial and data.spatial['longitude'] is not None:
                spatial_parts.append(f"longitude {data.spatial['longitude']:.2f}")
            if 'depth' in data.spatial and data.spatial['depth'] is not None:
                spatial_parts.append(f"depth {data.spatial['depth']:.1f}m")
            
            if spatial_parts:
                parts.append(f"Location: {', '.join(spatial_parts)}")
        
        # Add temporal information
        if data.temporal and 'date' in data.temporal:
            parts.append(f"Date: {data.temporal['date']}")
        
        # Add metadata
        if data.metadata:
            meta_parts = []
            for key, value in data.metadata.items():
                if value and key in ['region', 'ocean', 'platform_type']:
                    meta_parts.append(f"{key}: {value}")
            if meta_parts:
                parts.append(f"Context: {', '.join(meta_parts)}")
        
        return ". ".join(parts)
    
    def encode_numerical_features(self, data: SimpleEmbeddingData) -> np.ndarray:
        """Encode numerical features into a vector."""
        features = []
        
        # Add parameter values
        param_keys = ['temperature', 'salinity', 'pressure', 'depth', 'oxygen']
        for key in param_keys:
            value = data.parameters.get(key, 0.0) if data.parameters else 0.0
            features.append(float(value) if value is not None else 0.0)
        
        # Add spatial features
        if data.spatial:
            features.extend([
                float(data.spatial.get('latitude', 0.0) or 0.0),
                float(data.spatial.get('longitude', 0.0) or 0.0),
                float(data.spatial.get('depth', 0.0) or 0.0)
            ])
        else:
            features.extend([0.0, 0.0, 0.0])
        
        # Add temporal features (as numerical)
        if data.temporal and 'date' in data.temporal:
            try:
                if isinstance(data.temporal['date'], datetime):
                    dt = data.temporal['date']
                elif isinstance(data.temporal['date'], str):
                    dt = datetime.fromisoformat(data.temporal['date'])
                else:
                    dt = datetime.now()
                
                features.extend([
                    float(dt.year),
                    float(dt.month),
                    float(dt.day),
                    float(dt.timetuple().tm_yday)  # day of year
                ])
            except:
                features.extend([2020.0, 1.0, 1.0, 1.0])  # defaults
        else:
            features.extend([2020.0, 1.0, 1.0, 1.0])
        
        return np.array(features, dtype=np.float32)
    
    def generate_embedding(self, data: SimpleEmbeddingData) -> Tuple[np.ndarray, Dict]:
        """Generate combined embedding for oceanographic data."""
        if not self.is_initialized:
            self.initialize()
        
        try:
            # Generate text embedding
            text_description = self.create_text_description(data)
            text_embedding = self.text_model.encode([text_description])[0]
            
            # Generate numerical embedding
            numerical_features = self.encode_numerical_features(data)
            
            # Normalize numerical features to similar scale as text embeddings
            if len(numerical_features) > 0:
                # Simple normalization
                numerical_features = numerical_features / (np.linalg.norm(numerical_features) + 1e-8)
                # Scale to match text embedding magnitude
                numerical_features = numerical_features * np.mean(np.abs(text_embedding))
            
            # Combine embeddings
            combined_embedding = np.concatenate([text_embedding, numerical_features])
            
            # Metadata about the embedding
            embedding_metadata = {
                'text_dim': len(text_embedding),
                'numerical_dim': len(numerical_features),
                'total_dim': len(combined_embedding),
                'text_description': text_description,
                'generation_time': datetime.now().isoformat(),
                'model': self.model_name
            }
            
            return combined_embedding, embedding_metadata
            
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            # Return zero embedding with error info
            default_dim = 384 + 12  # MiniLM + numerical features
            return np.zeros(default_dim), {'error': str(e)}
    
    def batch_generate_embeddings(self, data_list: List[SimpleEmbeddingData]) -> List[Tuple[np.ndarray, Dict]]:
        """Generate embeddings for multiple data points."""
        if not self.is_initialized:
            self.initialize()
        
        results = []
        
        try:
            # Extract all text descriptions
            text_descriptions = [self.create_text_description(data) for data in data_list]
            
            # Batch encode text
            logger.info(f"Batch encoding {len(text_descriptions)} text descriptions...")
            text_embeddings = self.text_model.encode(text_descriptions)
            
            # Process each item
            for i, data in enumerate(data_list):
                try:
                    text_embedding = text_embeddings[i]
                    numerical_features = self.encode_numerical_features(data)
                    
                    # Normalize and combine
                    if len(numerical_features) > 0:
                        numerical_features = numerical_features / (np.linalg.norm(numerical_features) + 1e-8)
                        numerical_features = numerical_features * np.mean(np.abs(text_embedding))
                    
                    combined_embedding = np.concatenate([text_embedding, numerical_features])
                    
                    embedding_metadata = {
                        'text_dim': len(text_embedding),
                        'numerical_dim': len(numerical_features),
                        'total_dim': len(combined_embedding),
                        'text_description': text_descriptions[i],
                        'generation_time': datetime.now().isoformat(),
                        'model': self.model_name,
                        'batch_index': i
                    }
                    
                    results.append((combined_embedding, embedding_metadata))
                    
                except Exception as e:
                    logger.error(f"Failed to process item {i}: {e}")
                    default_dim = 384 + 12
                    results.append((np.zeros(default_dim), {'error': str(e), 'batch_index': i}))
            
            logger.info(f"Batch embedding generation completed: {len(results)} embeddings")
            return results
            
        except Exception as e:
            logger.error(f"Batch embedding generation failed: {e}")
            # Return zero embeddings for all items
            default_dim = 384 + 12
            return [(np.zeros(default_dim), {'error': str(e)}) for _ in data_list]
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of generated embeddings."""
        if not self.is_initialized:
            self.initialize()
        
        # MiniLM-L6-v2 produces 384-dimensional embeddings
        # Plus 12 numerical features (5 params + 3 spatial + 4 temporal)
        return 384 + 12
    
    def similarity_search(self, query_embedding: np.ndarray, embeddings: List[np.ndarray], top_k: int = 5) -> List[Tuple[int, float]]:
        """Simple cosine similarity search."""
        try:
            query_norm = query_embedding / (np.linalg.norm(query_embedding) + 1e-8)
            similarities = []
            
            for i, embedding in enumerate(embeddings):
                embedding_norm = embedding / (np.linalg.norm(embedding) + 1e-8)
                similarity = np.dot(query_norm, embedding_norm)
                similarities.append((i, float(similarity)))
            
            # Sort by similarity and return top_k
            similarities.sort(key=lambda x: x[1], reverse=True)
            return similarities[:top_k]
            
        except Exception as e:
            logger.error(f"Similarity search failed: {e}")
            return []

def create_sample_data() -> SimpleEmbeddingData:
    """Create sample data for testing."""
    return SimpleEmbeddingData(
        text="Temperature measurement from ARGO float in Arabian Sea",
        parameters={
            'temperature': 25.3,
            'salinity': 35.2,
            'pressure': 10.5,
            'depth': 100.0
        },
        spatial={
            'latitude': 15.5,
            'longitude': 65.2,
            'depth': 100.0
        },
        temporal={
            'date': datetime(2023, 6, 15)
        },
        metadata={
            'region': 'Arabian Sea',
            'platform_type': 'ARGO Float'
        }
    )

async def test_embeddings():
    """Test the embedding generator."""
    print("Testing Simple Embedding Generator")
    print("=" * 40)
    
    generator = SimpleEmbeddingGenerator()
    
    # Test single embedding
    sample_data = create_sample_data()
    embedding, metadata = generator.generate_embedding(sample_data)
    
    print(f"Generated embedding shape: {embedding.shape}")
    print(f"Text description: {metadata['text_description']}")
    print(f"Dimensions - Text: {metadata['text_dim']}, Numerical: {metadata['numerical_dim']}")
    
    # Test batch embeddings
    batch_data = [create_sample_data() for _ in range(3)]
    batch_results = generator.batch_generate_embeddings(batch_data)
    
    print(f"\nBatch processing: {len(batch_results)} embeddings generated")
    
    # Test similarity search
    embeddings = [result[0] for result in batch_results]
    similarities = generator.similarity_search(embedding, embeddings, top_k=2)
    print(f"Similarity search results: {similarities}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_embeddings())