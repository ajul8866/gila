"""Graph Memory - Knowledge graph untuk AGI CLI
Menyimpan hubungan antar memories dan konsep
"""

import asyncio
import json
import sqlite3
import time
from typing import Dict, List, Optional, Set, Tuple, Any
from pathlib import Path
import logging
import uuid


class GraphMemory:
    """Graph-based memory system untuk knowledge relationships"""

    def __init__(self, storage_path: str = "knowledge/graph.db"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)

        # Database connection
        self._conn = None

        # In-memory cache untuk frequently accessed nodes
        self.node_cache: Dict[str, Dict] = {}
        self.edge_cache: Dict[str, Dict] = {}
        self.cache_size_limit = 1000

        self.logger = logging.getLogger("graph_memory")

    async def initialize(self) -> None:
        """Initialize graph memory system"""
        self.logger.info("🕸️ Initializing graph memory...")

        # Initialize database
        self._init_database()

        self.logger.info("✅ Graph memory ready")

    def _init_database(self) -> None:
        """Initialize SQLite database untuk graph storage"""
        self._conn = sqlite3.connect(self.storage_path)
        cursor = self._conn.cursor()

        # Create nodes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS nodes (
                id TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                label TEXT,
                properties TEXT,
                created_at REAL DEFAULT (strftime('%s', 'now')),
                last_accessed REAL DEFAULT (strftime('%s', 'now')),
                access_count INTEGER DEFAULT 0
            )
        """)

        # Create edges table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS edges (
                id TEXT PRIMARY KEY,
                source_id TEXT NOT NULL,
                target_id TEXT NOT NULL,
                relationship TEXT NOT NULL,
                weight REAL DEFAULT 1.0,
                properties TEXT,
                created_at REAL DEFAULT (strftime('%s', 'now')),
                FOREIGN KEY (source_id) REFERENCES nodes (id),
                FOREIGN KEY (target_id) REFERENCES nodes (id)
            )
        """)

        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_node_type ON nodes(type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_node_label ON nodes(label)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_edge_source ON edges(source_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_edge_target ON edges(target_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_edge_relationship ON edges(relationship)")

        self._conn.commit()

    async def add_node(self, node_id: str, node_type: str, label: str = None,
                      properties: Dict = None) -> None:
        """Tambah node ke graph"""
        cursor = self._conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO nodes
            (id, type, label, properties, last_accessed)
            VALUES (?, ?, ?, ?, ?)
        """, (
            node_id,
            node_type,
            label,
            json.dumps(properties or {}),
            time.time()
        ))
        self._conn.commit()

        # Update cache
        self.node_cache[node_id] = {
            "id": node_id,
            "type": node_type,
            "label": label,
            "properties": properties or {},
            "last_accessed": time.time()
        }

        # Limit cache size
        if len(self.node_cache) > self.cache_size_limit:
            oldest = min(self.node_cache.items(), key=lambda x: x[1]["last_accessed"])
            del self.node_cache[oldest[0]]

    async def add_edge(self, source_id: str, target_id: str, relationship: str,
                      weight: float = 1.0, properties: Dict = None) -> None:
        """Tambah edge (relationship) antar nodes"""
        edge_id = str(uuid.uuid4())

        cursor = self._conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO edges
            (id, source_id, target_id, relationship, weight, properties)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            edge_id,
            source_id,
            target_id,
            relationship,
            weight,
            json.dumps(properties or {})
        ))
        self._conn.commit()

        # Update cache
        self.edge_cache[edge_id] = {
            "id": edge_id,
            "source_id": source_id,
            "target_id": target_id,
            "relationship": relationship,
            "weight": weight,
            "properties": properties or {}
        }

        # Limit cache size
        if len(self.edge_cache) > self.cache_size_limit:
            oldest_key = next(iter(self.edge_cache))
            del self.edge_cache[oldest_key]

    async def add_memory_node(self, memory_fragment, metadata: Dict = None) -> None:
        """Tambah memory sebagai node ke graph"""
        properties = {
            "content": memory_fragment.content,
            "type": memory_fragment.type,
            "importance": memory_fragment.importance,
            "timestamp": memory_fragment.timestamp,
            **(metadata or {})
        }

        await self.add_node(
            memory_fragment.id,
            "memory",
            memory_fragment.type,
            properties
        )

    async def add_relationship(self, source_id: str, target_id: str, relationship: str,
                             weight: float = 1.0) -> None:
        """Tambah relationship antar memories"""
        await self.add_edge(source_id, target_id, relationship, weight)

    async def get_node(self, node_id: str) -> Optional[Dict]:
        """Dapatkan node berdasarkan ID"""
        # Check cache first
        if node_id in self.node_cache:
            return self.node_cache[node_id].copy()

        cursor = self._conn.cursor()
        cursor.execute("SELECT * FROM nodes WHERE id = ?", (node_id,))
        row = cursor.fetchone()

        if row:
            node = {
                "id": row[0],
                "type": row[1],
                "label": row[2],
                "properties": json.loads(row[3]) if row[3] else {},
                "created_at": row[4],
                "last_accessed": row[5],
                "access_count": row[6]
            }

            # Update access
            cursor.execute(
                "UPDATE nodes SET last_accessed = ?, access_count = access_count + 1 WHERE id = ?",
                (time.time(), node_id)
            )
            self._conn.commit()

            return node

        return None

    async def get_related_nodes(self, node_id: str, relationship: str = None,
                              max_depth: int = 1) -> List[str]:
        """Dapatkan nodes yang terhubung dengan node tertentu"""
        cursor = self._conn.cursor()

        if relationship:
            cursor.execute("""
                SELECT target_id FROM edges
                WHERE source_id = ? AND relationship = ?
                UNION
                SELECT source_id FROM edges
                WHERE target_id = ? AND relationship = ?
            """, (node_id, relationship, node_id, relationship))
        else:
            cursor.execute("""
                SELECT target_id FROM edges WHERE source_id = ?
                UNION
                SELECT source_id FROM edges WHERE target_id = ?
            """, (node_id, node_id))

        related = [row[0] for row in cursor.fetchall()]

        # Recursive search untuk depth > 1
        if max_depth > 1:
            additional = []
            for related_id in related:
                additional.extend(
                    await self.get_related_nodes(related_id, relationship, max_depth - 1)
                )
            related.extend(additional)

        return list(set(related))  # Remove duplicates

    async def find_path(self, source_id: str, target_id: str,
                       max_length: int = 5) -> Optional[List[str]]:
        """Temukan path antar dua nodes"""
        # Simple BFS implementation
        visited = set()
        queue = [(source_id, [source_id])]

        while queue and len(queue[0][1]) <= max_length:
            current, path = queue.pop(0)

            if current == target_id:
                return path

            if current in visited:
                continue

            visited.add(current)

            # Get neighbors
            neighbors = await self.get_related_nodes(current)

            for neighbor in neighbors:
                if neighbor not in visited:
                    queue.append((neighbor, path + [neighbor]))

        return None

    async def query_nodes(self, node_type: str = None, label: str = None,
                         properties_filter: Dict = None) -> List[Dict]:
        """Query nodes berdasarkan kriteria"""
        cursor = self._conn.cursor()
        query = "SELECT * FROM nodes WHERE 1=1"
        params = []

        if node_type:
            query += " AND type = ?"
            params.append(node_type)

        if label:
            query += " AND label LIKE ?"
            params.append(f"%{label}%")

        cursor.execute(query, params)
        rows = cursor.fetchall()

        results = []
        for row in rows:
            node = {
                "id": row[0],
                "type": row[1],
                "label": row[2],
                "properties": json.loads(row[3]) if row[3] else {},
                "created_at": row[4],
                "last_accessed": row[5],
                "access_count": row[6]
            }

            # Apply properties filter
            if properties_filter:
                match = True
                for key, value in properties_filter.items():
                    if key not in node["properties"] or node["properties"][key] != value:
                        match = False
                        break
                if match:
                    results.append(node)
            else:
                results.append(node)

        return results

    async def get_node_neighbors(self, node_id: str, relationship: str = None) -> List[Dict]:
        """Dapatkan detail neighbor nodes"""
        related_ids = await self.get_related_nodes(node_id, relationship)

        neighbors = []
        for related_id in related_ids:
            node = await self.get_node(related_id)
            if node:
                # Get edge properties
                cursor = self._conn.cursor()
                cursor.execute("""
                    SELECT relationship, weight, properties FROM edges
                    WHERE (source_id = ? AND target_id = ?) OR (source_id = ? AND target_id = ?)
                """, (node_id, related_id, related_id, node_id))

                edge_rows = cursor.fetchall()
                edges = []
                for edge_row in edge_rows:
                    edges.append({
                        "relationship": edge_row[0],
                        "weight": edge_row[1],
                        "properties": json.loads(edge_row[2]) if edge_row[2] else {}
                    })

                node["edges"] = edges
                neighbors.append(node)

        return neighbors

    async def update_node_properties(self, node_id: str, properties: Dict) -> None:
        """Update properties node"""
        existing = await self.get_node(node_id)
        if existing:
            existing["properties"].update(properties)
            cursor = self._conn.cursor()
            cursor.execute(
                "UPDATE nodes SET properties = ? WHERE id = ?",
                (json.dumps(existing["properties"]), node_id)
            )
            self._conn.commit()

    async def delete_node(self, node_id: str) -> None:
        """Hapus node dan semua edges terkait"""
        cursor = self._conn.cursor()
        cursor.execute("DELETE FROM edges WHERE source_id = ? OR target_id = ?", (node_id, node_id))
        cursor.execute("DELETE FROM nodes WHERE id = ?", (node_id,))
        self._conn.commit()

        # Remove from cache
        if node_id in self.node_cache:
            del self.node_cache[node_id]

    async def get_graph_stats(self) -> Dict:
        """Dapatkan statistik graph"""
        cursor = self._conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM nodes")
        total_nodes = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM edges")
        total_edges = cursor.fetchone()[0]

        cursor.execute("SELECT type, COUNT(*) FROM nodes GROUP BY type")
        nodes_by_type = dict(cursor.fetchall())

        cursor.execute("SELECT relationship, COUNT(*) FROM edges GROUP BY relationship")
        edges_by_relationship = dict(cursor.fetchall())

        return {
            "total_nodes": total_nodes,
            "total_edges": total_edges,
            "nodes_by_type": nodes_by_type,
            "edges_by_relationship": edges_by_relationship,
            "cache_size": {
                "nodes": len(self.node_cache),
                "edges": len(self.edge_cache)
            }
        }