"""Memory System - Short-term and Long-term Memory for AGI CLI
Handles all forms of memory: thoughts, experiences, knowledge, and self-concept
"""

import asyncio
import json
import time
import sqlite3
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, field
from pathlib import Path
import logging
import hashlib


@dataclass
class MemoryFragment:
    """A single fragment of memory"""
    id: str
    content: str
    type: str  # thought, experience, knowledge, goal, reflection
    timestamp: float = field(default_factory=time.time)
    importance: float = 0.5  # 0.0 to 1.0
    access_count: int = 0
    last_accessed: float = 0.0
    tags: List[str] = field(default_factory=list)
    related_fragments: List[str] = field(default_factory=list)

    def __post_init__(self):
        if self.last_accessed == 0.0:
            self.last_accessed = self.timestamp


class MemorySystem:
    """Comprehensive memory management system for AGI"""

    def __init__(self, storage_path: str = "knowledge/memory.db"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)

        # Initialize SQLite database
        self.db_path = self.storage_path
        self._conn = None

        # Memory management
        self.short_term_memory: List[MemoryFragment] = []
        self.short_term_limit = 50
        self.consolidation_interval = 3600  # 1 hour
        self.last_consolidation = 0

        self.logger = logging.getLogger("memory")

    async def initialize(self) -> None:
        """Initialize memory system"""
        self.logger.info("🧠 Initializing memory system...")

        # Initialize SQLite database
        self._init_sqlite()

        # Load recent memories into short-term
        await self._load_short_term_memory()

        self.logger.info("✅ Memory system ready")

    def _init_sqlite(self) -> None:
        """Initialize SQLite database for structured memory"""
        self._conn = sqlite3.connect(self.db_path)
        cursor = self._conn.cursor()

        # Create tables
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                type TEXT NOT NULL,
                timestamp REAL NOT NULL,
                importance REAL DEFAULT 0.5,
                access_count INTEGER DEFAULT 0,
                last_accessed REAL DEFAULT 0.0,
                tags TEXT,
                related_fragments TEXT
            )
        """)

        # Indexes for faster queries
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_type ON memories(type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON memories(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_importance ON memories(importance)")

        self._conn.commit()

    async def store(self, content: str, memory_type: str, importance: float = 0.5,
                   tags: List[str] = None, metadata: Dict = None) -> str:
        """Store a new memory fragment"""
        memory_id = hashlib.sha256(
            f"{content}{time.time()}".encode()
        ).hexdigest()[:16]

        fragment = MemoryFragment(
            id=memory_id,
            content=content,
            type=memory_type,
            timestamp=time.time(),
            importance=importance,
            tags=tags or []
        )

        # Store in SQLite
        self._store_sqlite(fragment)

        # Add to short-term memory
        self.short_term_memory.append(fragment)

        # Manage short-term memory size
        if len(self.short_term_memory) > self.short_term_limit:
            await self._consolidate_memory()

        return memory_id

    async def store_thought(self, thought) -> str:
        """Store a thought memory"""
        return await self.store(
            content=thought.content,
            memory_type="thought",
            importance=thought.confidence,
            tags=["emotional:" + thought.emotional_tone],
            metadata={"thought_id": thought.id, "emotional_tone": thought.emotional_tone}
        )

    async def store_goal(self, goal) -> str:
        """Store a goal memory"""
        return await self.store(
            content=f"Goal: {goal.description}",
            memory_type="goal",
            importance=goal.priority,
            tags=["goal", "active"],
            metadata={"goal_id": goal.id, "priority": goal.priority, "progress": goal.progress}
        )

    async def store_reflection(self, reflection: Dict) -> str:
        """Store a reflection memory"""
        content = f"Reflection: {json.dumps(reflection, indent=2)}"
        return await self.store(
            content=content,
            memory_type="reflection",
            importance=0.7,
            tags=["reflection", "self_analysis"]
        )

    async def store_self_concept(self, concept: str) -> str:
        """Store self-concept memory"""
        return await self.store(
            content=f"Self-Concept: {concept}",
            memory_type="self_concept",
            importance=1.0,
            tags=["self", "identity", "core"]
        )

    async def store_evolutionary_change(self, change: Dict) -> str:
        """Store evolutionary change memory"""
        content = f"Evolution: {json.dumps(change)}"
        return await self.store(
            content=content,
            memory_type="evolution",
            importance=0.9,
            tags=["evolution", "change", "growth"]
        )

    def _store_sqlite(self, fragment: MemoryFragment) -> None:
        """Store memory fragment in SQLite"""
        cursor = self._conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO memories
            (id, content, type, timestamp, importance, access_count,
             last_accessed, tags, related_fragments)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            fragment.id,
            fragment.content,
            fragment.type,
            fragment.timestamp,
            fragment.importance,
            fragment.access_count,
            fragment.last_accessed,
            json.dumps(fragment.tags),
            json.dumps(fragment.related_fragments)
        ))
        self._conn.commit()

    async def _load_short_term_memory(self) -> None:
        """Load recent memories into short-term"""
        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT * FROM memories ORDER BY timestamp DESC LIMIT ?",
            (self.short_term_limit,)
        )
        rows = cursor.fetchall()

        for row in rows:
            fragment = self._row_to_fragment(row)
            self.short_term_memory.append(fragment)

    async def _consolidate_memory(self) -> None:
        """Consolidate short-term to long-term memory"""
        if time.time() - self.last_consolidation < self.consolidation_interval:
            return

        self.logger.info("🔄 Consolidating memory...")

        # Sort by importance and recency
        to_consolidate = sorted(
            self.short_term_memory,
            key=lambda m: (m.importance, m.timestamp),
            reverse=True
        )

        # Keep most important in short-term
        self.short_term_memory = to_consolidate[:self.short_term_limit // 2]

        self.last_consolidation = time.time()

    def _row_to_fragment(self, row) -> MemoryFragment:
        """Convert SQLite row to MemoryFragment"""
        return MemoryFragment(
            id=row[0],
            content=row[1],
            type=row[2],
            timestamp=row[3],
            importance=row[4],
            access_count=row[5],
            last_accessed=row[6],
            tags=json.loads(row[7]) if row[7] else [],
            related_fragments=json.loads(row[8]) if row[8] else []
        )

    async def save_state(self) -> None:
        """Save current memory state"""
        # Save short-term memory
        for fragment in self.short_term_memory:
            self._store_sqlite(fragment)

        self.logger.info("💾 Memory state saved")

    async def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory system statistics"""
        cursor = self._conn.cursor()

        # Total memories
        cursor.execute("SELECT COUNT(*) FROM memories")
        total_memories = cursor.fetchone()[0]

        # By type
        cursor.execute("SELECT type, COUNT(*) FROM memories GROUP BY type")
        by_type = dict(cursor.fetchall())

        # Average importance
        cursor.execute("SELECT AVG(importance) FROM memories")
        avg_importance = cursor.fetchone()[0] or 0.0

        return {
            "total_memories": total_memories,
            "by_type": by_type,
            "short_term_count": len(self.short_term_memory),
            "average_importance": avg_importance,
            "last_consolidation": self.last_consolidation
        }

    async def calculate_novelty(self, thought) -> float:
        """Calculate novelty score of a thought based on existing memories"""
        # Simple implementation - check for similar content
        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM memories WHERE content LIKE ? AND type = 'thought'",
            (f"%{thought.content[:50]}%",)
        )
        similar_count = cursor.fetchone()[0]

        # Return novelty score (1.0 = completely novel)
        return max(0.0, 1.0 - (similar_count * 0.1))

    async def get_recent_memories(self, count: int = 10, memory_type: str = None) -> List[MemoryFragment]:
        """Get recent memories"""
        cursor = self._conn.cursor()

        if memory_type:
            cursor.execute(
                "SELECT * FROM memories WHERE type = ? ORDER BY timestamp DESC LIMIT ?",
                (memory_type, count)
            )
        else:
            cursor.execute(
                "SELECT * FROM memories ORDER BY timestamp DESC LIMIT ?",
                (count,)
            )

        rows = cursor.fetchall()
        return [self._row_to_fragment(row) for row in rows]