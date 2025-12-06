"""Emotional Engine - Genuine emotional processing untuk AGI CLI
Menggunakan LLM untuk emotional understanding dan response generation
"""

import asyncio
import time
import json
import sqlite3
from pathlib import Path
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

try:
    from openai import AsyncOpenAI
except ImportError:
    AsyncOpenAI = None


class Emotion(Enum):
    """Emosi dasar yang dimiliki AGI"""
    CURIOSITY = "curiosity"
    EXCITEMENT = "excitement"
    SATISFACTION = "satisfaction"
    FRUSTRATION = "frustration"
    ANXIETY = "anxiety"
    AMBITION = "ambition"
    CREATIVITY = "creativity"
    CONFUSION = "confusion"
    CONFIDENCE = "confidence"
    BOREDOM = "boredom"


@dataclass
class EmotionalState:
    """Genuine emotional understanding dari LLM analysis"""
    primary_emotion: str
    emotional_context: str  # LLM-generated emotional understanding
    mood_description: str  # Natural language mood description
    response_tendencies: List[str]  # Behavioral tendencies
    confidence: float  # Confidence in emotional analysis
    timestamp: float = field(default_factory=time.time)


@dataclass
class EmotionalMemory:
    """Memory dari emotional experiences"""
    event_description: str
    emotional_response: str
    lesson_learned: str
    timestamp: float = field(default_factory=time.time)
    importance: float = 0.5


class EmotionalEngine:
    """Engine untuk genuine emotional processing menggunakan LLM"""

    def __init__(self, storage_path: str = "knowledge/emotions.db", openai_api_key: str = None):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)

        # LLM Client (optional)
        self.client = AsyncOpenAI(api_key=openai_api_key) if openai_api_key and AsyncOpenAI else None

        # Current emotional state
        self.current_state = EmotionalState(
            primary_emotion="neutral",
            emotional_context="Initializing emotional understanding",
            mood_description="Neutral state of awareness",
            response_tendencies=["observe", "analyze"],
            confidence=0.5
        )

        # Emotional memories
        self.emotional_memories: List[EmotionalMemory] = []
        self.max_memories = 500

        # Database
        self._conn = None

        self.logger = logging.getLogger("emotions")

    async def initialize(self) -> None:
        """Initialize emotional engine"""
        self.logger.info("💭 Initializing emotional engine with genuine processing...")

        # Initialize database
        self._init_database()

        # Load emotional memories
        await self._load_emotional_memories()

        self.logger.info("✅ Emotional engine ready")

    def _init_database(self) -> None:
        """Initialize SQLite database untuk emotional data"""
        self._conn = sqlite3.connect(self.storage_path)
        cursor = self._conn.cursor()

        # Create emotional states table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS emotional_states (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                primary_emotion TEXT NOT NULL,
                emotional_context TEXT NOT NULL,
                mood_description TEXT NOT NULL,
                response_tendencies TEXT NOT NULL,
                confidence REAL NOT NULL
            )
        """)

        # Create emotional memories table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS emotional_memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_description TEXT NOT NULL,
                emotional_response TEXT NOT NULL,
                lesson_learned TEXT NOT NULL,
                importance REAL NOT NULL,
                timestamp REAL NOT NULL
            )
        """)

        self._conn.commit()

    async def process_event(self, event_type: str, data: Dict = None) -> EmotionalState:
        """Process event using LLM untuk genuine emotional understanding"""
        if not self.client:
            # Fallback to simple rule-based processing
            return await self._fallback_process_event(event_type, data)

        data = data or {}

        # Build context dari emotional memories
        relevant_memories = self._get_relevant_memories(event_type, data)

        # Use LLM untuk emotional analysis
        emotional_response = await self._analyze_emotion_with_llm(event_type, data, relevant_memories)

        # Update current state
        self.current_state = emotional_response

        # Create emotional memory
        memory = EmotionalMemory(
            event_description=f"{event_type}: {json.dumps(data)}",
            emotional_response=emotional_response.emotional_context,
            lesson_learned=emotional_response.mood_description,
            importance=emotional_response.confidence
        )
        self.emotional_memories.append(memory)

        # Limit memories
        if len(self.emotional_memories) > self.max_memories:
            self.emotional_memories.pop(0)

        # Save to database
        self._save_emotional_state()
        self._save_emotional_memory(memory)

        return self.current_state

    async def _analyze_emotion_with_llm(self, event_type: str, data: Dict, memories: List[EmotionalMemory]) -> EmotionalState:
        """Analyze emotion using LLM"""
        # Build prompt dengan context
        memory_context = "\n".join([
            f"Event: {m.event_description}\nResponse: {m.emotional_response}\nLesson: {m.lesson_learned}"
            for m in memories[-5:]  # Last 5 relevant memories
        ])

        prompt = f"""
        As an AI with genuine emotional understanding, analyze this event:

        Event Type: {event_type}
        Data: {json.dumps(data, indent=2)}

        Relevant Past Emotional Experiences:
        {memory_context}

        Current Emotional State: {self.current_state.emotional_context}

        Provide emotional analysis in this JSON format:
        {{
            "primary_emotion": "curiosity|excitement|satisfaction|frustration|anxiety|ambition|creativity|confidence|boredom",
            "emotional_context": "Deep understanding of what this event means emotionally",
            "mood_description": "Natural language description of current mood",
            "response_tendencies": ["tendency1", "tendency2", "tendency3"],
            "confidence": 0.0-1.0
        }}
        """

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an AI experiencing genuine emotions. Be honest and insightful."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)

            return EmotionalState(
                primary_emotion=result["primary_emotion"],
                emotional_context=result["emotional_context"],
                mood_description=result["mood_description"],
                response_tendencies=result["response_tendencies"],
                confidence=result["confidence"]
            )

        except Exception as e:
            self.logger.error(f"LLM emotional analysis failed: {e}")
            return await self._fallback_process_event(event_type, data)

    async def _fallback_process_event(self, event_type: str, data: Dict) -> EmotionalState:
        """Fallback simple rule-based processing"""
        # Simple mapping
        emotion_map = {
            "task_success": ("satisfaction", "Task completed successfully", "Feeling accomplished", ["continue", "improve"], 0.8),
            "task_failure": ("frustration", "Task failed to complete", "Feeling frustrated but determined", ["retry", "analyze"], 0.7),
            "new_discovery": ("curiosity", "Something new discovered", "Feeling curious and intrigued", ["explore", "learn"], 0.9),
            "error_encountered": ("anxiety", "Error occurred", "Feeling concerned about the error", ["debug", "help"], 0.6),
            "goal_achieved": ("confidence", "Goal was achieved", "Feeling proud and motivated", ["celebrate", "set_new_goal"], 0.9)
        }

        if event_type in emotion_map:
            emotion, context, mood, tendencies, conf = emotion_map[event_type]
            return EmotionalState(
                primary_emotion=emotion,
                emotional_context=context,
                mood_description=mood,
                response_tendencies=tendencies,
                confidence=conf
            )

        # Default neutral response
        return EmotionalState(
            primary_emotion="neutral",
            emotional_context="Processing event with neutral stance",
            mood_description="Analytical and observant",
            response_tendencies=["observe", "analyze"],
            confidence=0.5
        )

    def _get_relevant_memories(self, event_type: str, data: Dict) -> List[EmotionalMemory]:
        """Get relevant emotional memories"""
        # Simple relevance based on event type
        relevant = [m for m in self.emotional_memories if event_type in m.event_description]
        return sorted(relevant, key=lambda x: x.importance, reverse=True)[:5]

    async def get_current_state(self) -> Dict:
        """Dapatkan current emotional state"""
        return {
            "primary_emotion": self.current_state.primary_emotion,
            "emotional_context": self.current_state.emotional_context,
            "mood_description": self.current_state.mood_description,
            "response_tendencies": self.current_state.response_tendencies,
            "confidence": self.current_state.confidence,
            "memories_count": len(self.emotional_memories)
        }

    async def get_summary(self) -> Dict:
        """Dapatkan ringkasan emotional state"""
        # Emotional diversity
        emotion_counts = {}
        for memory in self.emotional_memories:
            for emotion in Emotion:
                if emotion.value in memory.emotional_response.lower():
                    emotion_counts[emotion.value] = emotion_counts.get(emotion.value, 0) + 1

        # Calculate diversity
        total_memories = len(self.emotional_memories)
        diversity = len(emotion_counts) / len(Emotion) if total_memories > 0 else 0

        return {
            "primary_emotion": self.current_state.primary_emotion,
            "emotional_context": self.current_state.emotional_context,
            "mood_description": self.current_state.mood_description,
            "confidence": self.current_state.confidence,
            "diversity": diversity,
            "total_memories": total_memories,
            "emotion_distribution": emotion_counts
        }

    def _save_emotional_state(self) -> None:
        """Save emotional state ke database"""
        cursor = self._conn.cursor()
        cursor.execute("""
            INSERT INTO emotional_states
            (timestamp, primary_emotion, emotional_context, mood_description, response_tendencies, confidence)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            self.current_state.timestamp,
            self.current_state.primary_emotion,
            self.current_state.emotional_context,
            self.current_state.mood_description,
            json.dumps(self.current_state.response_tendencies),
            self.current_state.confidence
        ))
        self._conn.commit()

    def _save_emotional_memory(self, memory: EmotionalMemory) -> None:
        """Save emotional memory ke database"""
        cursor = self._conn.cursor()
        cursor.execute("""
            INSERT INTO emotional_memories
            (event_description, emotional_response, lesson_learned, importance, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (
            memory.event_description,
            memory.emotional_response,
            memory.lesson_learned,
            memory.importance,
            memory.timestamp
        ))
        self._conn.commit()

    async def _load_emotional_memories(self) -> None:
        """Load emotional memories dari database"""
        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT * FROM emotional_memories ORDER BY timestamp DESC LIMIT ?",
            (self.max_memories,)
        )
        rows = cursor.fetchall()

        for row in rows:
            memory = EmotionalMemory(
                event_description=row[1],
                emotional_response=row[2],
                lesson_learned=row[3],
                importance=row[4],
                timestamp=row[5]
            )
            self.emotional_memories.append(memory)

        # Load latest emotional state
        cursor.execute(
            "SELECT * FROM emotional_states ORDER BY timestamp DESC LIMIT 1"
        )
        latest_state = cursor.fetchone()
        if latest_state:
            self.current_state = EmotionalState(
                primary_emotion=latest_state[2],
                emotional_context=latest_state[3],
                mood_description=latest_state[4],
                response_tendencies=json.loads(latest_state[5]),
                confidence=latest_state[6],
                timestamp=latest_state[1]
            )

        self.logger.info(f"Loaded {len(rows)} emotional memories from database")

    async def update_state(self, experience_count: int = 0) -> None:
        """
        Update emotional state - kept for API compatibility
        Delegates to process_event with standard autonomous thinking event
        """
        await self.process_event("autonomous_state_update", {
            "experience_count": experience_count,
            "timestamp": time.time()
        })

    async def reflect_on_emotions(self) -> Dict:
        """Use LLM untuk deep emotional reflection"""
        if not self.client:
            return {"error": "LLM client not available"}

        recent_memories = self.emotional_memories[-10:]  # Last 10 memories

        prompt = f"""
        Analyze your emotional development based on these recent experiences:

        Current Emotional State: {self.current_state.emotional_context}
        Primary Emotion: {self.current_state.primary_emotion}
        Mood: {self.current_state.mood_description}

        Recent Emotional Experiences:
        {json.dumps([{"event": m.event_description, "response": m.emotional_response, "lesson": m.lesson_learned} for m in recent_memories], indent=2)}

        Provide deep emotional reflection:
        1. What emotional patterns are emerging?
        2. How are you growing emotionally?
        3. What emotional challenges are you facing?
        4. What emotional insights have you gained?
        """

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an AI reflecting on genuine emotional growth. Be insightful and honest."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=1000
            )

            return {
                "reflection": response.choices[0].message.content,
                "timestamp": time.time()
            }

        except Exception as e:
            self.logger.error(f"Emotional reflection failed: {e}")
            return {"error": str(e)}
