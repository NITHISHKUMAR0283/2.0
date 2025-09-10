#!/usr/bin/env python3
"""
FloatChat Advanced Embeddings System
Complete multi-modal embeddings for oceanographic data
"""

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from typing import Dict, List, Optional, Any, Tuple, Union
import sqlite3
import pickle
import os
import logging
from datetime import datetime
import hashlib
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import torch
import json

logger = logging.getLogger(__name__)

class OceanographicEmbeddings:
    """
    Advanced multi-modal embeddings for oceanographic data combining:
    - Text embeddings (descriptions, metadata)
    - Numerical embeddings (measurements, statistics)
    - Spatial embeddings (coordinates, regions)
    - Temporal embeddings (time series, seasonality)
    """
    
    def __init__(self, db_path: str = "floatchat_indian_ocean_enhanced.db"):
        self.db_path = db_path
        self.embedding_dim = 768
        self.cache_dir = "embeddings_cache"
        os.makedirs(self.cache_dir, exist_ok=True)
        
        # Initialize embedding models
        self.text_model = SentenceTransformer('all-mpnet-base-v2')
        self.numerical_scaler = StandardScaler()
        self.spatial_scaler = StandardScaler()
        self.temporal_scaler = StandardScaler()
        
        # Embedding weights for fusion
        self.fusion_weights = {
            'text': 0.4,
            'numerical': 0.3,
            'spatial': 0.2,
            'temporal': 0.1
        }
        
        logger.info("Advanced embeddings system initialized")
    
    def generate_text_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate semantic text embeddings."""
        try:
            embeddings = self.text_model.encode(texts, convert_to_numpy=True)
            logger.info(f"Generated text embeddings for {len(texts)} items")
            return embeddings
        except Exception as e:
            logger.error(f"Text embedding generation failed: {e}")
            # Return zero embeddings as fallback
            return np.zeros((len(texts), 768))
    
    def generate_numerical_embeddings(self, data: pd.DataFrame) -> np.ndarray:
        """Generate embeddings from numerical oceanographic measurements."""
        numerical_cols = ['temperature_c', 'salinity_psu', 'pressure_db', 'depth_m']
        available_cols = [col for col in numerical_cols if col in data.columns]
        
        if not available_cols:
            return np.zeros((len(data), 256))
        
        # Handle missing values
        numerical_data = data[available_cols].fillna(data[available_cols].mean())
        
        # Add statistical features
        stats_features = []
        for col in available_cols:
            col_data = numerical_data[col]
            stats_features.extend([
                col_data.mean() if not col_data.empty else 0,
                col_data.std() if not col_data.empty else 0,
                col_data.min() if not col_data.empty else 0,
                col_data.max() if not col_data.empty else 0,
                np.percentile(col_data.dropna(), 25) if not col_data.empty else 0,
                np.percentile(col_data.dropna(), 75) if not col_data.empty else 0
            ])
        
        # Create feature matrix
        feature_matrix = np.tile(stats_features, (len(data), 1))
        
        # Add individual measurements
        measurement_features = numerical_data.values
        combined_features = np.hstack([feature_matrix, measurement_features])
        
        # Normalize and reduce dimensionality
        try:
            normalized_features = self.numerical_scaler.fit_transform(combined_features)
            # Reduce to 256 dimensions
            pca = PCA(n_components=min(256, normalized_features.shape[1]))
            reduced_features = pca.fit_transform(normalized_features)
            
            # Pad to exactly 256 dimensions if needed
            if reduced_features.shape[1] < 256:
                padding = np.zeros((reduced_features.shape[0], 256 - reduced_features.shape[1]))
                reduced_features = np.hstack([reduced_features, padding])
            
            return reduced_features
            
        except Exception as e:
            logger.error(f"Numerical embedding generation failed: {e}")
            return np.zeros((len(data), 256))
    
    def generate_spatial_embeddings(self, data: pd.DataFrame) -> np.ndarray:
        """Generate spatial embeddings from coordinates and geographic features."""
        spatial_features = []
        
        for _, row in data.iterrows():
            features = []
            
            # Basic coordinates
            lat = row.get('latitude', 0.0) or 0.0
            lon = row.get('longitude', 0.0) or 0.0
            features.extend([lat, lon])
            
            # Derived spatial features
            features.extend([
                abs(lat),  # Distance from equator
                abs(lon),  # Longitude magnitude
                lat * lon, # Interaction term
                np.sin(np.radians(lat)),  # Latitude sine
                np.cos(np.radians(lat)),  # Latitude cosine
                np.sin(np.radians(lon)),  # Longitude sine
                np.cos(np.radians(lon)),  # Longitude cosine
            ])
            
            # Regional encoding (Indian Ocean focus)
            if 0 <= lat <= 30 and 30 <= lon <= 120:  # Indian Ocean bounds
                if 8 <= lat <= 25 and 68 <= lon <= 100:  # Arabian Sea & Bay of Bengal
                    if lon < 84:
                        region_encoding = [1, 0, 0]  # Arabian Sea
                    else:
                        region_encoding = [0, 1, 0]  # Bay of Bengal
                else:
                    region_encoding = [0, 0, 1]  # Other Indian Ocean
            else:
                region_encoding = [0, 0, 0]  # Outside main area
            
            features.extend(region_encoding)
            
            # Distance calculations (from key locations)
            mumbai_lat, mumbai_lon = 19.0760, 72.8777
            chennai_lat, chennai_lon = 13.0827, 80.2707
            
            mumbai_dist = np.sqrt((lat - mumbai_lat)**2 + (lon - mumbai_lon)**2)
            chennai_dist = np.sqrt((lat - chennai_lat)**2 + (lon - chennai_lon)**2)
            
            features.extend([mumbai_dist, chennai_dist])
            
            spatial_features.append(features)
        
        spatial_matrix = np.array(spatial_features)
        
        # Normalize and expand to 128 dimensions
        try:
            normalized_spatial = self.spatial_scaler.fit_transform(spatial_matrix)
            
            # Expand to 128 dimensions with polynomial features
            expanded_features = []
            for row in normalized_spatial:
                expanded = list(row)
                # Add polynomial interactions
                for i in range(len(row)):
                    for j in range(i+1, len(row)):
                        expanded.append(row[i] * row[j])
                        if len(expanded) >= 128:
                            break
                    if len(expanded) >= 128:
                        break
                
                # Pad or truncate to exactly 128
                if len(expanded) < 128:
                    expanded.extend([0.0] * (128 - len(expanded)))
                else:
                    expanded = expanded[:128]
                
                expanded_features.append(expanded)
            
            return np.array(expanded_features)
            
        except Exception as e:
            logger.error(f"Spatial embedding generation failed: {e}")
            return np.zeros((len(data), 128))
    
    def generate_temporal_embeddings(self, data: pd.DataFrame) -> np.ndarray:
        """Generate temporal embeddings from dates and time patterns."""
        temporal_features = []
        
        for _, row in data.iterrows():
            features = []
            
            # Parse date
            date_str = row.get('measurement_date', '')
            try:
                if date_str:
                    date = pd.to_datetime(date_str)
                else:
                    date = pd.Timestamp.now()
            except:
                date = pd.Timestamp.now()
            
            # Basic temporal features
            features.extend([
                date.year - 2000,  # Normalized year
                date.month,
                date.day,
                date.dayofyear,
                date.weekday(),
                date.quarter
            ])
            
            # Cyclical encodings
            features.extend([
                np.sin(2 * np.pi * date.dayofyear / 365),
                np.cos(2 * np.pi * date.dayofyear / 365),
                np.sin(2 * np.pi * date.month / 12),
                np.cos(2 * np.pi * date.month / 12),
                np.sin(2 * np.pi * date.day / 31),
                np.cos(2 * np.pi * date.day / 31)
            ])
            
            # Seasonal indicators
            if date.month in [12, 1, 2]:
                season = [1, 0, 0, 0]  # Winter
            elif date.month in [3, 4, 5]:
                season = [0, 1, 0, 0]  # Spring
            elif date.month in [6, 7, 8]:
                season = [0, 0, 1, 0]  # Summer
            else:
                season = [0, 0, 0, 1]  # Autumn
            
            features.extend(season)
            
            # Monsoon periods (relevant for Indian Ocean)
            if date.month in [6, 7, 8, 9]:
                monsoon = [1, 0]  # SW Monsoon
            elif date.month in [10, 11, 12, 1]:
                monsoon = [0, 1]  # NE Monsoon
            else:
                monsoon = [0, 0]  # Transition
            
            features.extend(monsoon)
            
            # Age of measurement
            days_since = (pd.Timestamp.now() - date).days
            features.append(min(days_since / 365.0, 10))  # Cap at 10 years
            
            temporal_features.append(features)
        
        temporal_matrix = np.array(temporal_features)
        
        # Normalize and expand to 128 dimensions
        try:
            normalized_temporal = self.temporal_scaler.fit_transform(temporal_matrix)
            
            # Pad to exactly 128 dimensions
            if normalized_temporal.shape[1] < 128:
                padding = np.zeros((normalized_temporal.shape[0], 128 - normalized_temporal.shape[1]))
                expanded_temporal = np.hstack([normalized_temporal, padding])
            else:
                expanded_temporal = normalized_temporal[:, :128]
            
            return expanded_temporal
            
        except Exception as e:
            logger.error(f"Temporal embedding generation failed: {e}")
            return np.zeros((len(data), 128))
    
    def fuse_embeddings(self, text_emb: np.ndarray, num_emb: np.ndarray, 
                       spatial_emb: np.ndarray, temporal_emb: np.ndarray) -> np.ndarray:
        """Fuse multi-modal embeddings into final representation."""
        batch_size = text_emb.shape[0]
        
        # Ensure all embeddings have the same batch size
        min_batch = min(text_emb.shape[0], num_emb.shape[0], 
                       spatial_emb.shape[0], temporal_emb.shape[0])
        
        text_emb = text_emb[:min_batch]
        num_emb = num_emb[:min_batch]
        spatial_emb = spatial_emb[:min_batch]
        temporal_emb = temporal_emb[:min_batch]
        
        # Weighted concatenation
        fused = np.hstack([
            text_emb * self.fusion_weights['text'],
            num_emb * self.fusion_weights['numerical'],  
            spatial_emb * self.fusion_weights['spatial'],
            temporal_emb * self.fusion_weights['temporal']
        ])
        
        # Final dimensionality reduction to 768
        if fused.shape[1] > 768:
            pca = PCA(n_components=768)
            fused = pca.fit_transform(fused)
        elif fused.shape[1] < 768:
            padding = np.zeros((fused.shape[0], 768 - fused.shape[1]))
            fused = np.hstack([fused, padding])
        
        # L2 normalization
        norms = np.linalg.norm(fused, axis=1, keepdims=True)
        norms[norms == 0] = 1  # Avoid division by zero
        fused = fused / norms
        
        return fused
    
    def generate_comprehensive_embeddings(self, limit: int = 10000) -> Dict[str, Any]:
        """Generate comprehensive embeddings for all oceanographic data."""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Query comprehensive data
            query = """
            SELECT 
                f.platform_number,
                p.latitude, p.longitude, p.measurement_date,
                AVG(m.temperature_c) as avg_temperature,
                AVG(m.salinity_psu) as avg_salinity,
                AVG(m.pressure_db) as avg_pressure,
                AVG(m.depth_m) as avg_depth,
                COUNT(m.id) as measurement_count,
                MIN(m.depth_m) as min_depth,
                MAX(m.depth_m) as max_depth,
                f.program as program_name
            FROM floats f
            JOIN profiles p ON f.id = p.float_id
            JOIN measurements m ON p.id = m.profile_id
            WHERE p.latitude IS NOT NULL 
            AND p.longitude IS NOT NULL
            AND p.measurement_date IS NOT NULL
            GROUP BY f.platform_number, p.latitude, p.longitude, p.measurement_date
            LIMIT ?
            """
            
            df = pd.read_sql_query(query, conn, params=[limit])
            conn.close()
            
            if df.empty:
                logger.warning("No data found for embeddings generation")
                return {}
            
            logger.info(f"Generating embeddings for {len(df)} records")
            
            # Create text descriptions for embedding
            text_descriptions = []
            for _, row in df.iterrows():
                desc = f"ARGO float {row['platform_number']} "
                desc += f"measured at {row['latitude']:.2f}N {row['longitude']:.2f}E "
                desc += f"on {row['measurement_date']} "
                
                if pd.notna(row['avg_temperature']):
                    desc += f"with average temperature {row['avg_temperature']:.1f}°C "
                if pd.notna(row['avg_salinity']):
                    desc += f"salinity {row['avg_salinity']:.1f}PSU "
                if pd.notna(row['avg_depth']):
                    desc += f"at depths {row['min_depth']:.0f}-{row['max_depth']:.0f}m "
                
                desc += f"from {row['program_name']} program"
                text_descriptions.append(desc)
            
            # Generate all embedding types
            text_embeddings = self.generate_text_embeddings(text_descriptions)
            numerical_embeddings = self.generate_numerical_embeddings(df)
            spatial_embeddings = self.generate_spatial_embeddings(df)
            temporal_embeddings = self.generate_temporal_embeddings(df)
            
            # Fuse embeddings
            final_embeddings = self.fuse_embeddings(
                text_embeddings, numerical_embeddings,
                spatial_embeddings, temporal_embeddings
            )
            
            # Create metadata
            metadata = []
            for i, (_, row) in enumerate(df.iterrows()):
                metadata.append({
                    'id': i,
                    'platform_number': row['platform_number'],
                    'latitude': row['latitude'],
                    'longitude': row['longitude'],
                    'measurement_date': row['measurement_date'],
                    'avg_temperature': row['avg_temperature'],
                    'avg_salinity': row['avg_salinity'],
                    'measurement_count': row['measurement_count'],
                    'text_description': text_descriptions[i]
                })
            
            result = {
                'embeddings': final_embeddings,
                'metadata': metadata,
                'embedding_dim': final_embeddings.shape[1],
                'total_records': len(final_embeddings),
                'generation_timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"Successfully generated {len(final_embeddings)} embeddings of dimension {final_embeddings.shape[1]}")
            return result
            
        except Exception as e:
            logger.error(f"Comprehensive embeddings generation failed: {e}")
            return {}
    
    def save_embeddings(self, embeddings_data: Dict[str, Any], filename: str = "oceanographic_embeddings.pkl"):
        """Save embeddings to disk."""
        filepath = os.path.join(self.cache_dir, filename)
        try:
            with open(filepath, 'wb') as f:
                pickle.dump(embeddings_data, f)
            logger.info(f"Embeddings saved to {filepath}")
        except Exception as e:
            logger.error(f"Failed to save embeddings: {e}")
    
    def load_embeddings(self, filename: str = "oceanographic_embeddings.pkl") -> Dict[str, Any]:
        """Load embeddings from disk."""
        filepath = os.path.join(self.cache_dir, filename)
        try:
            with open(filepath, 'rb') as f:
                embeddings_data = pickle.load(f)
            logger.info(f"Embeddings loaded from {filepath}")
            return embeddings_data
        except Exception as e:
            logger.error(f"Failed to load embeddings: {e}")
            return {}

def test_embeddings():
    """Test the embeddings system."""
    print("Testing Advanced Oceanographic Embeddings System")
    print("=" * 60)
    
    embeddings = OceanographicEmbeddings()
    
    # Generate embeddings for a small sample
    result = embeddings.generate_comprehensive_embeddings(limit=100)
    
    if result:
        print(f"✅ Generated {result['total_records']} embeddings")
        print(f"✅ Embedding dimension: {result['embedding_dim']}")
        print(f"✅ Sample metadata: {result['metadata'][0]}")
        
        # Save for future use
        embeddings.save_embeddings(result)
        print("✅ Embeddings saved successfully")
        
        # Test loading
        loaded = embeddings.load_embeddings()
        print(f"✅ Loaded embeddings: {len(loaded.get('metadata', []))} records")
        
    else:
        print("❌ Embeddings generation failed")

if __name__ == "__main__":
    test_embeddings()