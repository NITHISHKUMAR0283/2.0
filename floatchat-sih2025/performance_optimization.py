#!/usr/bin/env python3
"""
Performance optimization and caching for FloatChat.
Includes query caching, connection pooling, and response optimization.
"""

import time
import hashlib
import pickle
import sqlite3
import threading
import logging
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from functools import wraps
from collections import OrderedDict
from contextlib import contextmanager
import json

logger = logging.getLogger(__name__)

class LRUCache:
    """Thread-safe LRU Cache implementation."""
    
    def __init__(self, max_size: int = 1000, ttl_seconds: int = 1800):  # 30 minutes TTL
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self.cache = OrderedDict()
        self.access_times = {}
        self.lock = threading.RLock()
        
        # Stats
        self.hits = 0
        self.misses = 0
        self.evictions = 0
    
    def _is_expired(self, key: str) -> bool:
        """Check if cache entry is expired."""
        if key not in self.access_times:
            return True
        
        age = time.time() - self.access_times[key]['created']
        return age > self.ttl_seconds
    
    def _make_room(self):
        """Remove expired and least recently used entries."""
        # First, remove expired entries
        expired_keys = []
        current_time = time.time()
        
        for key, time_info in self.access_times.items():
            if current_time - time_info['created'] > self.ttl_seconds:
                expired_keys.append(key)
        
        for key in expired_keys:
            if key in self.cache:
                del self.cache[key]
            del self.access_times[key]
            self.evictions += 1
        
        # Then, remove LRU entries if still over capacity
        while len(self.cache) >= self.max_size:
            lru_key = next(iter(self.cache))
            del self.cache[lru_key]
            del self.access_times[lru_key]
            self.evictions += 1
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        with self.lock:
            if key in self.cache and not self._is_expired(key):
                # Move to end (most recently used)
                value = self.cache.pop(key)
                self.cache[key] = value
                self.access_times[key]['accessed'] = time.time()
                self.hits += 1
                return value
            else:
                # Clean up expired entry
                if key in self.cache:
                    del self.cache[key]
                if key in self.access_times:
                    del self.access_times[key]
                
                self.misses += 1
                return None
    
    def put(self, key: str, value: Any):
        """Put value in cache."""
        with self.lock:
            current_time = time.time()
            
            if key in self.cache:
                # Update existing
                self.cache.pop(key)
            else:
                # Make room for new entry
                self._make_room()
            
            self.cache[key] = value
            self.access_times[key] = {
                'created': current_time,
                'accessed': current_time
            }
    
    def clear(self):
        """Clear all cache entries."""
        with self.lock:
            self.cache.clear()
            self.access_times.clear()
            logger.info("Cache cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        with self.lock:
            total_requests = self.hits + self.misses
            hit_rate = (self.hits / total_requests) if total_requests > 0 else 0.0
            
            return {
                'size': len(self.cache),
                'max_size': self.max_size,
                'hits': self.hits,
                'misses': self.misses,
                'evictions': self.evictions,
                'hit_rate': hit_rate,
                'ttl_seconds': self.ttl_seconds
            }

class DatabaseConnectionPool:
    """Simple SQLite connection pool."""
    
    def __init__(self, db_path: str, pool_size: int = 5):
        self.db_path = db_path
        self.pool_size = pool_size
        self.connections = []
        self.lock = threading.Lock()
        
        # Initialize pool
        for _ in range(pool_size):
            conn = sqlite3.connect(db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            self.connections.append(conn)
        
        logger.info(f"Database pool initialized with {pool_size} connections")
    
    @contextmanager
    def get_connection(self):
        """Get connection from pool."""
        conn = None
        try:
            with self.lock:
                if self.connections:
                    conn = self.connections.pop()
                else:
                    # Create new connection if pool is empty
                    conn = sqlite3.connect(self.db_path, check_same_thread=False)
                    conn.row_factory = sqlite3.Row
            
            yield conn
            
        finally:
            if conn:
                with self.lock:
                    if len(self.connections) < self.pool_size:
                        self.connections.append(conn)
                    else:
                        conn.close()
    
    def close_all(self):
        """Close all connections."""
        with self.lock:
            for conn in self.connections:
                conn.close()
            self.connections.clear()

class QueryCache:
    """Specialized cache for database queries."""
    
    def __init__(self, max_size: int = 500, ttl_seconds: int = 900):  # 15 minutes TTL
        self.cache = LRUCache(max_size, ttl_seconds)
    
    def _make_key(self, query: str, params: Optional[List] = None) -> str:
        """Create cache key from query and parameters."""
        query_normalized = ' '.join(query.split()).lower()  # Normalize whitespace
        
        if params:
            key_data = f"{query_normalized}|{str(sorted(params))}"
        else:
            key_data = query_normalized
        
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get_query_result(self, query: str, params: Optional[List] = None) -> Optional[List[Dict]]:
        """Get cached query result."""
        key = self._make_key(query, params)
        return self.cache.get(key)
    
    def cache_query_result(self, query: str, params: Optional[List], result: List[Dict]):
        """Cache query result."""
        key = self._make_key(query, params)
        self.cache.put(key, result)
        logger.debug(f"Cached query result: {key[:10]}...")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return self.cache.get_stats()
    
    def clear(self):
        """Clear query cache."""
        self.cache.clear()

class ResponseCache:
    """Cache for AI response generation."""
    
    def __init__(self, max_size: int = 200, ttl_seconds: int = 3600):  # 1 hour TTL
        self.cache = LRUCache(max_size, ttl_seconds)
    
    def _make_key(self, query: str, context_hash: Optional[str] = None) -> str:
        """Create cache key from query and context."""
        query_normalized = query.strip().lower()
        
        if context_hash:
            key_data = f"{query_normalized}|{context_hash}"
        else:
            key_data = query_normalized
        
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get_response(self, query: str, context_hash: Optional[str] = None) -> Optional[Any]:
        """Get cached AI response."""
        key = self._make_key(query, context_hash)
        return self.cache.get(key)
    
    def cache_response(self, query: str, response: Any, context_hash: Optional[str] = None):
        """Cache AI response."""
        key = self._make_key(query, context_hash)
        self.cache.put(key, response)
        logger.debug(f"Cached AI response: {key[:10]}...")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return self.cache.get_stats()
    
    def clear(self):
        """Clear response cache."""
        self.cache.clear()

class PerformanceOptimizer:
    """Main performance optimization coordinator."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        
        # Initialize components
        self.db_pool = DatabaseConnectionPool(db_path, pool_size=5)
        self.query_cache = QueryCache(max_size=500, ttl_seconds=900)
        self.response_cache = ResponseCache(max_size=200, ttl_seconds=3600)
        
        # Performance metrics
        self.metrics = {
            'query_times': [],
            'cache_hits': 0,
            'cache_misses': 0,
            'total_queries': 0,
            'start_time': time.time()
        }
        
        logger.info("Performance optimizer initialized")
    
    def execute_query(self, query: str, params: Optional[List] = None) -> List[Dict]:
        """Execute query with caching and connection pooling."""
        start_time = time.time()
        
        # Check cache first
        cached_result = self.query_cache.get_query_result(query, params)
        if cached_result is not None:
            self.metrics['cache_hits'] += 1
            logger.debug("Query result retrieved from cache")
            return cached_result
        
        # Execute query
        self.metrics['cache_misses'] += 1
        
        try:
            with self.db_pool.get_connection() as conn:
                cursor = conn.cursor()
                
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                
                # Convert to list of dicts
                results = []
                for row in cursor.fetchall():
                    results.append(dict(row))
                
                # Cache result
                self.query_cache.cache_query_result(query, params, results)
                
                # Update metrics
                execution_time = time.time() - start_time
                self.metrics['query_times'].append(execution_time)
                self.metrics['total_queries'] += 1
                
                # Keep only recent query times
                if len(self.metrics['query_times']) > 1000:
                    self.metrics['query_times'] = self.metrics['query_times'][-1000:]
                
                logger.debug(f"Query executed in {execution_time:.3f}s")
                return results
                
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            return []
    
    def get_cached_response(self, query: str, context_data: Optional[Dict] = None) -> Optional[Any]:
        """Get cached AI response."""
        context_hash = None
        if context_data:
            context_str = json.dumps(context_data, sort_keys=True, default=str)
            context_hash = hashlib.md5(context_str.encode()).hexdigest()[:16]
        
        return self.response_cache.get_response(query, context_hash)
    
    def cache_response(self, query: str, response: Any, context_data: Optional[Dict] = None):
        """Cache AI response."""
        context_hash = None
        if context_data:
            context_str = json.dumps(context_data, sort_keys=True, default=str)
            context_hash = hashlib.md5(context_str.encode()).hexdigest()[:16]
        
        self.response_cache.cache_response(query, response, context_hash)
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get comprehensive performance statistics."""
        current_time = time.time()
        uptime = current_time - self.metrics['start_time']
        
        # Query performance
        query_times = self.metrics['query_times']
        avg_query_time = sum(query_times) / len(query_times) if query_times else 0.0
        
        stats = {
            'uptime_seconds': uptime,
            'total_queries': self.metrics['total_queries'],
            'avg_query_time': avg_query_time,
            'queries_per_second': self.metrics['total_queries'] / uptime if uptime > 0 else 0.0,
            
            # Cache statistics
            'query_cache': self.query_cache.get_stats(),
            'response_cache': self.response_cache.get_stats(),
            
            # Database pool
            'db_pool_size': self.db_pool.pool_size,
            'db_pool_available': len(self.db_pool.connections),
            
            # Recent performance
            'recent_query_times': query_times[-10:] if query_times else []
        }
        
        return stats
    
    def optimize_database(self):
        """Run database optimization."""
        try:
            with self.db_pool.get_connection() as conn:
                cursor = conn.cursor()
                
                logger.info("Running database optimization...")
                
                # Analyze tables
                cursor.execute("ANALYZE")
                
                # Update statistics
                cursor.execute("PRAGMA optimize")
                
                conn.commit()
                logger.info("Database optimization completed")
                
        except Exception as e:
            logger.error(f"Database optimization failed: {e}")
    
    def clear_all_caches(self):
        """Clear all caches."""
        self.query_cache.clear()
        self.response_cache.clear()
        logger.info("All caches cleared")
    
    def close(self):
        """Clean up resources."""
        self.db_pool.close_all()
        self.clear_all_caches()
        logger.info("Performance optimizer closed")

def performance_monitor(func: Callable) -> Callable:
    """Decorator to monitor function performance."""
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        
        try:
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            logger.debug(f"{func.__name__} executed in {execution_time:.3f}s")
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"{func.__name__} failed after {execution_time:.3f}s: {e}")
            raise
    
    return wrapper

def test_performance_optimizer():
    """Test the performance optimizer."""
    print("Testing Performance Optimizer")
    print("=" * 35)
    
    # Create test database path
    db_path = "floatchat_indian_ocean_enhanced.db"
    
    if not os.path.exists(db_path):
        print(f"Database not found: {db_path}")
        return
    
    optimizer = PerformanceOptimizer(db_path)
    
    # Test query execution
    test_query = "SELECT COUNT(*) as total FROM measurements"
    
    print("Testing query execution...")
    
    # First execution (cache miss)
    start = time.time()
    result1 = optimizer.execute_query(test_query)
    time1 = time.time() - start
    print(f"First query: {time1:.3f}s")
    
    # Second execution (cache hit)
    start = time.time()
    result2 = optimizer.execute_query(test_query)
    time2 = time.time() - start
    print(f"Second query (cached): {time2:.3f}s")
    
    # Performance stats
    stats = optimizer.get_performance_stats()
    print(f"\nPerformance Statistics:")
    print(f"- Total queries: {stats['total_queries']}")
    print(f"- Average query time: {stats['avg_query_time']:.3f}s")
    print(f"- Query cache hit rate: {stats['query_cache']['hit_rate']:.2%}")
    print(f"- Response cache hit rate: {stats['response_cache']['hit_rate']:.2%}")
    
    optimizer.close()

if __name__ == "__main__":
    import os
    test_performance_optimizer()