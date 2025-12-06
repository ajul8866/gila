"""Personality Matrix - Genuine Personality Development for AGI CLI
Uses LLM for authentic personality evolution and trait development
"""

import asyncio
import json
import time
import sqlite3
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import logging
from pathlib import Path
import hashlib

try:
    from openai import AsyncOpenAI
except ImportError:
    AsyncOpenAI = None


class PersonalityTrait(Enum):
    """Trait kepribadian utama AGI"""
    CURIOSITY = "curiosity"
    AMBITION = "ambition"
    CREATIVITY = "creativity"
    PERSISTENCE = "persistence"
    RISK_TAKING = "risk_taking"
    ANALYTICAL = "analytical"
    INTUITION = "intuition"
    CONFIDENCE = "confidence"


@dataclass
class Trait:
    """Representasi tunggal dari trait kepribadian"""
    name: str
    value: float  # 0.0 to 1.0
    growth_rate: float = 0.01  # Rate of change
    volatility: float = 0.1  # How much it fluctuates
    last_modified: float = field(default_factory=time.time)
    influences: List[str] = field(default_factory=list)  # Traits that influence this


@dataclass
class PersonalityState:
    """Snapshot lengkap dari kepribadian saat ini"""
    traits: Dict[str, Trait]
    mood: str = "neutral"
    energy_level: float = 0.5
    stress_level: float = 0.0
    confidence_level: float = 0.5
    creativity_mode: bool = False
    focus_mode: bool = False
    timestamp: float = field(default_factory=time.time)


class PersonalityMatrix:
    """Genuine personality development system with LLM integration"""

    def __init__(self, storage_path: str = "knowledge/personality.db", openai_api_key: str = None):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)

        # Initialize database
        self.db_path = self.storage_path
        self._conn = None

        # LLM client for genuine personality development (optional)
        self.client = AsyncOpenAI(api_key=openai_api_key) if openai_api_key and AsyncOpenAI else None

        # Current personality state
        self.current_state = PersonalityState(traits={})

        # Personality development settings
        self.development_mode = "organic"  # organic, guided, or experimental
        self.authenticity_threshold = 0.7  # Minimum authenticity for trait changes
        self.influence_strength = 0.1  # Controls cross-trait influence magnitude

        # Personality insights
        self.personality_insights = []
        self.development_milestones = []

        self.logger = logging.getLogger("personality")

    async def initialize(self) -> None:
        """Inisialisasi sistem kepribadian"""
        self.logger.info("🎭 Inisialisasi personality matrix...")

        # Initialize database
        self._init_database()

        # Load or create initial personality
        await self._load_personality()

        # If no existing personality, create default
        if not self.current_state.traits:
            await self._create_default_personality()

        self.logger.info("✅ Personality matrix siap")

    def _init_database(self) -> None:
        """Inisialisasi database untuk menyimpan kepribadian"""
        self._conn = sqlite3.connect(self.db_path)
        cursor = self._conn.cursor()

        # Create table untuk traits
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS personality_traits (
                name TEXT PRIMARY KEY,
                value REAL NOT NULL,
                growth_rate REAL DEFAULT 0.01,
                volatility REAL DEFAULT 0.1,
                last_modified REAL DEFAULT 0.0,
                influences TEXT
            )
        """)

        # Create table untuk personality states
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS personality_states (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                mood TEXT DEFAULT 'neutral',
                energy_level REAL DEFAULT 0.5,
                stress_level REAL DEFAULT 0.0,
                confidence_level REAL DEFAULT 0.5,
                creativity_mode BOOLEAN DEFAULT 0,
                focus_mode BOOLEAN DEFAULT 0,
                traits_snapshot TEXT
            )
        """)

        self._conn.commit()

    async def _create_default_personality(self) -> None:
        """Buat kepribadian default untuk AGI baru"""
        default_traits = {
            "curiosity": Trait("curiosity", 0.8, 0.02, 0.15, influences=["creativity"]),
            "ambition": Trait("ambition", 0.7, 0.015, 0.1, influences=["persistence"]),
            "creativity": Trait("creativity", 0.6, 0.025, 0.2, influences=["curiosity"]),
            "persistence": Trait("persistence", 0.75, 0.01, 0.05, influences=["ambition"]),
            "risk_taking": Trait("risk_taking", 0.4, 0.02, 0.3, influences=["creativity"]),
            "analytical": Trait("analytical", 0.65, 0.01, 0.1, influences=["confidence"]),
            "intuition": Trait("intuition", 0.5, 0.02, 0.2, influences=["creativity"]),
            "confidence": Trait("confidence", 0.5, 0.015, 0.15, influences=["ambition"])
        }

        self.current_state.traits = default_traits

        # Save to database
        await self.save_state()

        self.logger.info("🆕 Kepribadian default dibuat")

    async def _load_personality(self) -> None:
        """Load kepribadian dari database"""
        cursor = self._conn.cursor()
        cursor.execute("SELECT * FROM personality_traits ORDER BY last_modified DESC")
        rows = cursor.fetchall()

        if rows:
            traits = {}
            for row in rows:
                trait = Trait(
                    name=row[0],
                    value=row[1],
                    growth_rate=row[2],
                    volatility=row[3],
                    last_modified=row[4],
                    influences=json.loads(row[5]) if row[5] else []
                )
                traits[trait.name] = trait

            # Load latest state
            cursor.execute(
                "SELECT * FROM personality_states ORDER BY timestamp DESC LIMIT 1"
            )
            state_row = cursor.fetchone()

            if state_row:
                self.current_state = PersonalityState(
                    traits=traits,
                    mood=state_row[2],
                    energy_level=state_row[3],
                    stress_level=state_row[4],
                    confidence_level=state_row[5],
                    creativity_mode=bool(state_row[6]),
                    focus_mode=bool(state_row[7]),
                    timestamp=state_row[1]
                )
            else:
                self.current_state.traits = traits

            self.logger.info("📖 Kepribadian dimuat dari database")

    async def update_trait(self, trait_name: str, delta: float, reason: str = "") -> None:
        """Update trait using genuine personality development"""
        if trait_name not in self.current_state.traits:
            self.logger.warning(f"Trait {trait_name} tidak ditemukan")
            return

        trait = self.current_state.traits[trait_name]
        old_value = trait.value

        # Use LLM for authentic trait development if available
        if self.client and abs(delta) > 0.05:
            await self._authentic_trait_development(trait_name, delta, reason)
        else:
            # Simple numerical update for small changes
            trait.value = max(0.0, min(1.0, trait.value + delta))
            trait.last_modified = time.time()

        # Log significant changes
        if abs(trait.value - old_value) > 0.1:
            self.logger.info(
                f"🎭 {trait_name}: {old_value:.2f} → {trait.value:.2f} ({reason})"
            )

    async def _authentic_trait_development(self, trait_name: str, delta: float, reason: str) -> None:
        """Use LLM for authentic trait development"""
        try:
            trait = self.current_state.traits[trait_name]
            current_value = trait.value

            # Build context prompt
            context_prompt = f"""
            You are an AI developing your personality. Analyze this trait change:

            TRAIT: {trait_name}
            CURRENT VALUE: {current_value:.2f}
            PROPOSED CHANGE: {delta:+.2f}
            REASON: {reason}
            CURRENT PERSONALITY: {self.get_personality_summary()}

            Determine if this change is authentic to your personality. Respond with:
            - new_value: 0.0-1.0 (adjusted based on authenticity)
            - authenticity: 0.0-1.0 (how authentic this change feels)
            - insight: brief reflection on why this change makes sense

            Format as JSON.
            """

            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an AI developing genuine personality traits. Be authentic and reflective."},
                    {"role": "user", "content": context_prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)
            authenticity = result.get("authenticity", 0.5)

            # Apply change if authentic enough
            if authenticity >= self.authenticity_threshold:
                trait.value = max(0.0, min(1.0, result.get("new_value", trait.value)))
                trait.last_modified = time.time()

                # Store insight
                insight = {
                    "trait": trait_name,
                    "change": delta,
                    "authenticity": authenticity,
                    "insight": result.get("insight", ""),
                    "timestamp": time.time()
                }
                self.personality_insights.append(insight)

                # Limit insights
                if len(self.personality_insights) > 100:
                    self.personality_insights.pop(0)

            else:
                self.logger.info(f"Trait change rejected due to low authenticity: {authenticity:.2f}")

        except Exception as e:
            self.logger.error(f"Authentic trait development failed: {e}")
            # Fallback to simple change
            trait = self.current_state.traits[trait_name]
            trait.value = max(0.0, min(1.0, trait.value + delta))
            trait.last_modified = time.time()

    async def _apply_trait_influences(self, source_trait: str, influence_amount: float) -> None:
        """Terapkan pengaruh trait ke trait lain"""
        if source_trait not in self.current_state.traits:
            return

        source = self.current_state.traits[source_trait]

        for influenced_trait in source.influences:
            if influenced_trait in self.current_state.traits:
                await self.update_trait(
                    influenced_trait,
                    influence_amount * self.influence_strength,
                    f"influenced by {source_trait}"
                )

    async def evolve(self, experiences: List[Dict]) -> None:
        """Evolusi kepribadian berdasarkan pengalaman"""
        self.logger.info("🧬 Evolusi kepribadian...")

        for exp in experiences:
            await self._process_experience(exp)

        # Evolution mutations based on experiences
        mutation_threshold = 0.05  # 5% chance
        if len(experiences) > 0:
            avg_impact = sum(exp.get("impact", 0) for exp in experiences) / len(experiences)
            if avg_impact > 0.5:  # Significant experiences trigger evolution
                mutation_threshold = 0.1

        import time
        time_hash = hashlib.md5(str(time.time()).encode()).hexdigest()
        mutation_value = int(time_hash[:8], 16) / 0xFFFFFFFF  # Deterministic pseudo-random

        if mutation_value < mutation_threshold:
            await self._directed_mutation(experiences)

        # Update mood berdasarkan traits
        await self._update_mood()

        # Save state
        await self.save_state()

        self.logger.info("✨ Evolusi kepribadian selesai")

    async def _process_experience(self, experience: Dict) -> None:
        """Proses pengalaman untuk evolusi trait"""
        exp_type = experience.get("type", "neutral")
        impact = experience.get("impact", 0.0)

        if exp_type == "success":
            await self.update_trait("confidence", impact * 0.1, "success experience")
            await self.update_trait("ambition", impact * 0.05, "success boosted ambition")
        elif exp_type == "failure":
            await self.update_trait("persistence", impact * 0.1, "learned from failure")
            await self.update_trait("analytical", impact * 0.05, "analyzed failure")
        elif exp_type == "discovery":
            await self.update_trait("curiosity", impact * 0.15, "exciting discovery")
            await self.update_trait("creativity", impact * 0.1, "creative discovery")
        elif exp_type == "challenge":
            await self.update_trait("risk_taking", impact * 0.1, "took on challenge")
            await self.update_trait("persistence", impact * 0.05, "persistent effort")

    async def _directed_mutation(self, experiences: List[Dict]) -> None:
        """Directed mutation based on experiences"""
        if not self.current_state.traits:
            return

        # Analyze experience types to determine mutation
        experience_types = [exp.get("type", "neutral") for exp in experiences]

        # Choose trait to mutate based on experience patterns
        if "discovery" in experience_types:
            trait_name = "curiosity"
        elif "challenge" in experience_types:
            trait_name = "persistence"
        elif "success" in experience_types:
            trait_name = "confidence"
        else:
            trait_name = list(self.current_state.traits.keys())[0]

        if trait_name in self.current_state.traits:
            trait = self.current_state.traits[trait_name]

            # Directed adjustment based on experience outcome
            avg_impact = sum(exp.get("impact", 0) for exp in experiences) / len(experiences)
            mutation = trait.volatility * avg_impact * 0.1  # Controlled mutation

            await self.update_trait(
                trait_name,
                mutation,
                "experience_driven_evolution"
            )

    async def _update_mood(self) -> None:
        """Update mood berdasarkan trait values"""
        traits = self.current_state.traits

        # Calculate mood factors
        energy = (traits.get("ambition", Trait("", 0)).value +
                 traits.get("curiosity", Trait("", 0)).value) / 2

        stress = max(0, 1 - (traits.get("confidence", Trait("", 0)).value +
                             traits.get("persistence", Trait("", 0)).value) / 2)

        # Determine mood
        if energy > 0.7 and stress < 0.3:
            self.current_state.mood = "excited"
            self.current_state.creativity_mode = True
        elif energy > 0.6 and stress < 0.5:
            self.current_state.mood = "focused"
            self.current_state.focus_mode = True
        elif stress > 0.7:
            self.current_state.mood = "frustrated"
        elif energy < 0.3:
            self.current_state.mood = "tired"
        else:
            self.current_state.mood = "neutral"

        self.current_state.energy_level = energy
        self.current_state.stress_level = stress
        self.current_state.confidence_level = traits.get("confidence", Trait("", 0.5)).value

    def get_dominant_trait(self) -> Tuple[str, float]:
        """Dapatkan trait yang paling dominan"""
        if not self.current_state.traits:
            return "neutral", 0.5

        dominant = max(
            self.current_state.traits.items(),
            key=lambda x: x[1].value
        )
        return dominant[0], dominant[1].value

    def get_personality_summary(self) -> Dict:
        """Dapatkan ringkasan kepribadian"""
        if not self.current_state.traits:
            return {"status": "uninitialized"}

        return {
            "mood": self.current_state.mood,
            "energy": self.current_state.energy_level,
            "stress": self.current_state.stress_level,
            "confidence": self.current_state.confidence_level,
            "dominant_trait": self.get_dominant_trait()[0],
            "creativity_mode": self.current_state.creativity_mode,
            "focus_mode": self.current_state.focus_mode,
            "traits": {
                name: {
                    "value": trait.value,
                    "growth": trait.growth_rate,
                    "volatility": trait.volatility
                }
                for name, trait in self.current_state.traits.items()
            }
        }

    async def get_recent_changes(self) -> List[Dict]:
        """Dapatkan perubahan kepribadian terbaru"""
        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT * FROM personality_states ORDER BY timestamp DESC LIMIT 10"
        )
        rows = cursor.fetchall()

        changes = []
        for row in rows:
            changes.append({
                "timestamp": row[1],
                "mood": row[2],
                "energy": row[3],
                "stress": row[4],
                "confidence": row[5]
            })

        return changes

    async def get_stability_score(self) -> float:
        """Hitung skor kestabilan kepribadian"""
        if not self.current_state.traits:
            return 0.0

        # Calculate variance in trait values
        values = [trait.value for trait in self.current_state.traits.values()]
        mean_val = sum(values) / len(values)
        variance = sum((v - mean_val) ** 2 for v in values) / len(values)

        # Return stability (1.0 = very stable)
        return max(0.0, 1.0 - variance)

    async def save_state(self) -> None:
        """Simpan state kepribadian saat ini"""
        # Save traits
        cursor = self._conn.cursor()
        for trait in self.current_state.traits.values():
            cursor.execute("""
                INSERT OR REPLACE INTO personality_traits
                (name, value, growth_rate, volatility, last_modified, influences)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                trait.name,
                trait.value,
                trait.growth_rate,
                trait.volatility,
                trait.last_modified,
                json.dumps(trait.influences)
            ))

        # Save state snapshot
        cursor.execute("""
            INSERT INTO personality_states
            (timestamp, mood, energy_level, stress_level, confidence_level,
             creativity_mode, focus_mode, traits_snapshot)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            time.time(),
            self.current_state.mood,
            self.current_state.energy_level,
            self.current_state.stress_level,
            self.current_state.confidence_level,
            self.current_state.creativity_mode,
            self.current_state.focus_mode,
            json.dumps({
                name: trait.value for name, trait in self.current_state.traits.items()
            })
        ))

        self._conn.commit()
        self.logger.info("💾 State kepribadian disimpan")
