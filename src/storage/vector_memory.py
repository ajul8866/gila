"""Vector Memory - Semantic similarity search untuk AGI CLI
Menyimpan dan mencari memories berdasarkan konteks semantik
"""

import asyncio
import json
import sqlite3
import time
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
import logging
import hashlib
import pickle
import numpy as np


class VectorMemory:
    """Vector-based memory system untuk semantic search"""

    def __init__(self, storage_path: str = "knowledge/vectors.db"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)

        # Database connection
        self._conn = None

        # Embeddings cache
        self.embedding_cache: Dict[str, np.ndarray] = {}
        self.cache_size_limit = 1000

        # Simple embedding function (dalam production, gunakan model yang lebih baik)
        self.logger = logging.getLogger("vector_memory")

    async def initialize(self) -> None:
        """Initialize vector memory system"""
        self.logger.info("🔍 Initializing vector memory...")

        # Initialize database
        self._init_database()

        self.logger.info("✅ Vector memory ready")

    def _init_database(self) -> None:
        """Initialize SQLite database untuk vector storage"""
        self._conn = sqlite3.connect(self.storage_path)
        cursor = self._conn.cursor()

        # Create vectors table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS vectors (
                id TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                vector_hash TEXT,
                timestamp REAL DEFAULT (strftime('%s', 'now')),
                metadata TEXT
            )
        """)

        # Create embeddings table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS embeddings (
                vector_id TEXT PRIMARY KEY,
                data BLOB NOT NULL,
                dimensions INTEGER NOT NULL,
                created_at REAL DEFAULT (strftime('%s', 'now'))
            )
        """)

        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_vector_timestamp ON vectors(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_vector_hash ON vectors(vector_hash)")

        self._conn.commit()

    async def get_embeddings(self, text: str) -> np.ndarray:
        """Generate embeddings untuk text"""
        # Check cache first
        text_hash = hashlib.sha256(text.encode()).hexdigest()[:16]
        if text_hash in self.embedding_cache:
            return self.embedding_cache[text_hash]

        # Simple embedding implementation
        # Dalam production, gunakan model seperti sentence-transformers
        words = text.lower().split()
        vocab = set(words)

        # Create simple frequency-based vector
        embedding = np.zeros(100)  # 100-dimensional vector

        for i, word in enumerate(words[:100]):
            # Simple hashing untuk menentukan posisi
            hash_val = int(hashlib.md5(word.encode()).hexdigest()[:8], 16)
            pos = hash_val % 100
            embedding[pos] += 1.0 / (i + 1)  # Decay factor

        # Normalize
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm

        # Cache if within limit
        if len(self.embedding_cache) < self.cache_size_limit:
            self.embedding_cache[text_hash] = embedding

        return embedding

    async def store(self, memory_id: str, content: str, embedding: np.ndarray,
                   metadata: Dict = None) -> None:
        """Store memory dengan embedding"""
        cursor = self._conn.cursor()

        # Calculate vector hash
        vector_bytes = pickle.dumps(embedding)
        vector_hash = hashlib.sha256(vector_bytes).hexdigest()[:16]

        # Store vector metadata
        cursor.execute("""
            INSERT OR REPLACE INTO vectors
            (id, content, vector_hash, metadata)
            VALUES (?, ?, ?, ?)
        """, (
            memory_id,
            content,
            vector_hash,
            json.dumps(metadata or {})
        ))

        # Store embedding data
        cursor.execute("""
            INSERT OR REPLACE INTO embeddings
            (vector_id, data, dimensions)
            VALUES (?, ?, ?)
        """, (
            memory_id,
            vector_bytes,
            len(embedding)
        ))

        self._conn.commit()

    async def search(self, query: str, limit: int = 10, min_similarity: float = 0.1) -> List[Dict]:
        """Cari memories berdasarkan similarity dengan query"""
        # Generate query embedding
        query_embedding = await self.get_embeddings(query)

        # Get all embeddings
        cursor = self._conn.cursor()
        cursor.execute("""
            SELECT v.id, v.content, v.metadata, e.data, v.timestamp
            FROM vectors v
            JOIN embeddings e ON v.id = e.vector_id
            ORDER BY v.timestamp DESC
        """)

        results = []
        for row in cursor.fetchall():
            memory_id, content, metadata, embedding_data, timestamp = row

            # Load embedding
            try:
                stored_embedding = pickle.loads(embedding_data)

                # Calculate similarity (cosine similarity)
                similarity = np.dot(query_embedding, stored_embedding)

                if similarity >= min_similarity:
                    results.append({
                        "id": memory_id,
                        "content": content,
                        "metadata": json.loads(metadata) if metadata else {},
                        "similarity": float(similarity),
                        "timestamp": timestamp
                    })
            except Exception as e:
                self.logger.error(f"Error loading embedding for {memory_id}: {e}")

        # Sort by similarity dan limit
        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:limit]

    async def find_similar(self, memory_id: str, limit: int = 5) -> List[Dict]:
        """Temukan memories yang similar dengan memory tertentu"""
        cursor = self._conn.cursor()
        cursor.execute("SELECT * FROM vectors WHERE id = ?", (memory_id,))
        row = cursor.fetchone()

        if not row:
            return []

        content = row[1]
        return await self.search(content, limit=limit, min_similarity=0.3)

    async def update_embeddings(self, memory_id: str, new_embedding: np.ndarray) -> None:
        """Update embedding untuk memory tertentu"""
        cursor = self._conn.cursor()

        vector_bytes = pickle.dumps(new_embedding)
        vector_hash = hashlib.sha256(vector_bytes).hexdigest()[:16]

        cursor.execute("""
            UPDATE embeddings SET data = ?, dimensions = ? WHERE vector_id = ?
        """, (vector_bytes, len(new_embedding), memory_id))

        cursor.execute("""
            UPDATE vectors SET vector_hash = ? WHERE id = ?
        """, (vector_hash, memory_id))

        self._conn.commit()

    async def delete_memory(self, memory_id: str) -> None:
        """Hapus memory dari vector storage"""
        cursor = self._conn.cursor()

        # Get the content first to find its cache key
        cursor.execute("SELECT content FROM vectors WHERE id = ?", (memory_id,))
        row = cursor.fetchone()

        if row:
            content = row[0]
            # Calculate the same hash key that get_embeddings uses
            cache_key = hashlib.sha256(content.encode()).hexdigest()[:16]

            # Remove from cache if exists
            if cache_key in self.embedding_cache:
                del self.embedding_cache[cache_key]

        # Delete from database
        cursor.execute("DELETE FROM vectors WHERE id = ?", (memory_id,))
        cursor.execute("DELETE FROM embeddings WHERE vector_id = ?", (memory_id,))
        self._conn.commit()

    async def get_stats(self) -> Dict:
        """Dapatkan statistik vector memory"""
        cursor = self._conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM vectors")
        total_memories = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM embeddings")
        total_embeddings = cursor.fetchone()[0]

        cursor.execute("SELECT AVG(dimensions) FROM embeddings")
        avg_dimensions = cursor.fetchone()[0]

        return {
            "total_memories": total_memories,
            "total_embeddings": total_embeddings,
            "average_dimensions": avg_dimensions or 0,
            "cache_size": len(self.embedding_cache)
        }

    async def cleanup_old_memories(self, days_old: int = 30) -> int:
        """Hapus memories yang lebih lama dari X hari"""
        cutoff_time = time.time() - (days_old * 24 * 3600)

        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT id FROM vectors WHERE timestamp < ?",
            (cutoff_time,)
        )
        old_ids = [row[0] for row in cursor.fetchall()]

        # Delete old memories
        for memory_id in old_ids:
            await self.delete_memory(memory_id)

        self.logger.info(f"Cleaned up {len(old_ids)} old memories")
        return len(old_ids)