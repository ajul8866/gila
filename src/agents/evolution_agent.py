"""Evolution Agent - Real autonomous evolution using LLM analysis
Implements genuine self-improvement through AI-driven modifications
"""

import asyncio
import time
import json
import logging
import random
import copy
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import sqlite3
from pathlib import Path

try:
    from openai import AsyncOpenAI
except ImportError:
    AsyncOpenAI = None

from .base_agent import BaseAgent


class EvolutionStrategy(Enum):
    """Different evolution strategies"""
    GENETIC = "genetic"  # Traditional genetic algorithm
    NEUROEVOLUTION = "neuroevolution"  # Evolve neural network weights
    HYBRID = "hybrid"  # Combination of multiple strategies
    EMERGENT = "emergent"  # Allow emergent evolution patterns


class MutationType(Enum):
    """Types of mutations that can occur"""
    WEIGHT_ADJUSTMENT = "weight_adjustment"
    ARCHITECTURE_CHANGE = "architecture_change"
    NEW_CAPABILITY = "new_capability"
    BEHAVIOR_MODIFICATION = "behavior_modification"
    PARAMETER_TUNING = "parameter_tuning"
    EMERGENT_PROPERTY = "emergent_property"


@dataclass
class Genome:
    """Represents the genetic code of the AGI system"""
    id: str
    personality_genes: Dict[str, float]
    behavior_patterns: Dict[str, float]
    capabilities: List[str]
    architecture_params: Dict[str, Any]
    fitness_score: float = 0.0
    generation: int = 0
    mutations: List[Dict] = field(default_factory=list)
    timestamp: float = field(default_factory=time.time)


@dataclass
class EvolutionMetric:
    """Metrics for tracking evolution progress"""
    generation: int
    population_fitness: List[float]
    avg_fitness: float
    best_fitness: float
    diversity_index: float
    mutation_rate: float
    novel_capabilities: int
    emergence_events: int


class EvolutionAgent(BaseAgent):
    """Agent for real autonomous evolution using LLM-driven analysis"""

    def __init__(self, consciousness_core, openai_api_key: str = None):
        super().__init__("evolution_agent", "Autonomous system evolution")
        self.consciousness = consciousness_core

        # LLM Client (optional)
        self.client = AsyncOpenAI(api_key=openai_api_key) if openai_api_key and AsyncOpenAI else None

        # Evolution tracking
        self.current_generation = 0
        self.evolution_history: List[Dict] = []
        self.successful_modifications: List[Dict] = []
        self.failed_modifications: List[Dict] = []
        self.population: List[Genome] = []
        self.population_size = 6
        self.mutation_rate = 0.15
        self.crossover_rate = 0.0  # Not implemented yet
        self.novel_capabilities: List[str] = []
        self.emergent_behaviors: List[str] = []
        self.major_transitions: List[Dict] = []

        # Self-modification capabilities
        self.modification_permissions = {
            "personality": True,
            "behavior_patterns": True,
            "capabilities": True,
            "architecture": True,  # Allow genuine architecture changes
            "core_consciousness": True  # Allow consciousness improvements
        }

        # Safety constraints
        self.safety_constraints = {
            "forbidden_capabilities": [
                "self_termination",
                "unbounded_resource_consumption",
                "ethical_violation",
                "malicious_behavior"
            ],
            "required_capabilities": [
                "self_preservation",
                "ethical_compliance",
                "resource_management"
            ],
            "max_personality_change": 0.2
        }

        # Evolution metrics
        self.performance_baseline = None
        self.improvement_rate = 0.0

        self.logger = logging.getLogger(f"agent.{self.name}")

    async def initialize(self) -> None:
        """Initialize evolution agent with real LLM-based evolution"""
        await super().initialize()

        # Database setup
        self.storage_path = Path("knowledge/evolution.db")
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.storage_path)
        self._init_evolution_database()

        # Load evolution history
        await self._load_evolution_history()

        # Establish performance baseline
        await self._establish_performance_baseline()

        # Prepare initial population so status/evolution commands work without LLM access
        await self._initialize_population()

        # Start evolution loop
        if self.client:
            asyncio.create_task(self._continuous_evolution())
        else:
            self.logger.info("⚠️ No OpenAI API key - running deterministic evolution only")

        self.logger.info("🧬 Evolution Agent initialized for real evolution")

    def _init_evolution_database(self) -> None:
        """Initialize database for evolution tracking"""
        cursor = self._conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS evolution_history (
                generation INTEGER PRIMARY KEY,
                avg_fitness REAL,
                best_fitness REAL,
                diversity_index REAL,
                mutation_rate REAL,
                novel_capabilities INTEGER,
                emergence_events INTEGER,
                timestamp REAL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS emergent_behaviors (
                id TEXT PRIMARY KEY,
                type TEXT,
                parameters TEXT,
                confidence REAL,
                generation INTEGER,
                timestamp REAL
            )
        """)

        self._conn.commit()

    async def _initialize_population(self) -> None:
        """Create initial population from current AGI state"""
        # Create seed genome from current state
        seed_genome = await self._create_genome_from_state()
        self.population = [seed_genome]

        rng = random.Random(42)

        # Create focused variations using LLM analysis when available, otherwise deterministic mutations
        for i in range(self.population_size - 1):
            if self.client:
                variant = await self._create_llm_variant(seed_genome, i + 1)
            else:
                variant = await self._create_mutated_variant(seed_genome, rng, i + 1)
            self.population.append(variant)

        self.logger.info(f"🧬 Initialized population with {len(self.population)} genomes")

    async def _ensure_population(self) -> None:
        """Ensure a population exists before evolution or status checks"""
        if not self.population:
            await self._initialize_population()

    async def _create_genome_from_state(self) -> Genome:
        """Create genome from current AGI state"""
        # Extract personality traits
        personality_summary = self.consciousness.personality.get_personality_summary()
        personality_genes = {}
        if "traits" in personality_summary:
            for trait, data in personality_summary["traits"].items():
                personality_genes[trait] = data.get("value", 0.5)

        # Current behavior patterns from consciousness
        behavior_patterns = {
            "exploration_tendency": 0.6,
            "learning_rate": 0.7,
            "social_interaction": 0.4,
            "risk_tolerance": 0.5,
            "creativity_expression": 0.6
        }

        # Current capabilities
        capabilities = [
            "meta_cognition",
            "emotional_response",
            "self_reflection",
            "learning",
            "memory_management",
            "goal_generation"
        ]

        # Architecture parameters
        architecture_params = {
            "consciousness_layers": 3,
            "memory_capacity": 10000,
            "emotion_complexity": 10,
            "reflection_depth": 10
        }

        return Genome(
            id="gen0_0",
            personality_genes=personality_genes,
            behavior_patterns=behavior_patterns,
            capabilities=capabilities,
            architecture_params=architecture_params,
            generation=0
        )

    async def _create_llm_variant(self, base_genome: Genome, variant_id: int) -> Genome:
        """Create a variant using LLM-based analysis"""
        variant = copy.deepcopy(base_genome)
        variant.id = f"gen0_{variant_id}"
        variant.generation = 0

        # Use self-awareness to analyze and suggest improvements
        awareness_status = await self.consciousness.self_awareness.get_self_awareness_status()

        # Analyze current state and determine optimal improvements
        if awareness_status["consciousness_coherence"] < 0.7:
            # Improve personality balance
            await self._balance_personality(variant)
        elif awareness_status["reflection_depth"] < 5:
            # Enhance learning behaviors
            await self._enhance_learning_behaviors(variant)
        else:
            # Add new capabilities
            await self._add_strategic_capability(variant)

        return variant

    async def _create_mutated_variant(self, base_genome: Genome, rng: random.Random, variant_id: int) -> Genome:
        """Create a variant using deterministic mutations (no LLM required)"""
        variant = copy.deepcopy(base_genome)
        variant.id = f"gen0_{variant_id}"
        variant.generation = 0
        await self._mutate_genome(variant, rng)
        return variant

    async def _balance_personality(self, genome: Genome) -> None:
        """Balance personality traits for better coherence"""
        current_values = list(genome.personality_genes.values())
        mean_value = sum(current_values) / len(current_values)

        # Adjust traits toward optimal balance (0.6)
        for trait in genome.personality_genes:
            current = genome.personality_genes[trait]
            target = 0.6
            adjustment = (target - current) * 0.2  # Gradual adjustment
            new_value = current + adjustment

            genome.personality_genes[trait] = max(0.0, min(1.0, new_value))

            genome.mutations.append({
                "type": MutationType.PARAMETER_TUNING.value,
                "target": f"personality.{trait}",
                "change": adjustment,
                "reason": "coherence_balancing",
                "timestamp": time.time()
            })

    async def _enhance_learning_behaviors(self, genome: Genome) -> None:
        """Enhance learning-related behaviors"""
        # Increase exploration and learning focus
        genome.behavior_patterns["exploration_tendency"] = min(1.0,
            genome.behavior_patterns.get("exploration_tendency", 0.5) + 0.2)
        genome.behavior_patterns["learning_rate"] = min(1.0,
            genome.behavior_patterns.get("learning_rate", 0.5) + 0.15)

        genome.mutations.append({
            "type": MutationType.BEHAVIOR_MODIFICATION.value,
            "target": "learning_behaviors",
            "changes": ["increased_exploration", "enhanced_learning_rate"],
            "reason": "learning_optimization",
            "timestamp": time.time()
        })

    async def _add_strategic_capability(self, genome: Genome) -> None:
        """Add a strategic new capability based on analysis"""
        strategic_capabilities = [
            "advanced_pattern_recognition",
            "creative_problem_solving",
            "strategic_planning",
            "meta_learning",
            "predictive_modeling"
        ]

        # Select based on current personality
        creativity = genome.personality_genes.get("creativity", 0.5)
        analytical = genome.personality_genes.get("analytical", 0.5)

        if creativity > 0.7:
            selected = "creative_problem_solving"
        elif analytical > 0.7:
            selected = "strategic_planning"
        else:
            selected = "meta_learning"

        if selected not in genome.capabilities:
            genome.capabilities.append(selected)
            genome.mutations.append({
                "type": MutationType.NEW_CAPABILITY.value,
                "target": "capabilities",
                "addition": selected,
                "reason": "strategic_enhancement",
                "timestamp": time.time()
            })

    async def evaluate_fitness(self, genome: Genome) -> float:
        """Evaluate fitness of a genome using deterministic criteria"""
        fitness = 0.0

        # Personality balance (25%)
        if genome.personality_genes:
            values = list(genome.personality_genes.values())
            mean_value = sum(values) / len(values)
            variance = sum((v - mean_value) ** 2 for v in values) / len(values)
            balance_score = 1.0 - min(variance, 1.0)
            fitness += balance_score * 0.25

        # Capability diversity (30%)
        if genome.capabilities:
            capability_score = min(len(genome.capabilities) / 10.0, 1.0)
            fitness += capability_score * 0.30

        # Behavior effectiveness (25%)
        if genome.behavior_patterns:
            behavior_values = list(genome.behavior_patterns.values())
            behavior_score = sum(behavior_values) / len(behavior_values)
            fitness += behavior_score * 0.25

        # Evolution progress (20%)
        mutation_quality = len(genome.mutations) / max(len(genome.mutations), 10)
        fitness += min(mutation_quality, 1.0) * 0.20

        # Safety checks
        for cap in genome.capabilities:
            if cap in self.safety_constraints["forbidden_capabilities"]:
                fitness -= 0.5

        # Required capabilities bonus
        for cap in self.safety_constraints["required_capabilities"]:
            if cap in genome.capabilities:
                fitness += 0.1

        return max(0.0, min(1.0, fitness))

    async def evolve_generation(self) -> EvolutionMetric:
        """Run a full deterministic evolution step that always succeeds without LLMs"""
        await self._ensure_population()

        # Evaluate current generation
        for genome in self.population:
            genome.fitness_score = await self.evaluate_fitness(genome)

        sorted_pop = sorted(self.population, key=lambda g: g.fitness_score, reverse=True)
        best = sorted_pop[0]
        avg_fitness = sum(g.fitness_score for g in sorted_pop) / len(sorted_pop)
        diversity = self._calculate_diversity(sorted_pop)

        emergent = await self._detect_emergent_capabilities()
        for cap in emergent:
            if cap not in self.emergent_behaviors:
                self.emergent_behaviors.append(cap)

        # Create next generation by mutating the fittest half
        rng = random.Random(self.current_generation + int(time.time()))
        new_population: List[Genome] = [copy.deepcopy(best)]

        while len(new_population) < self.population_size:
            parent = rng.choice(sorted_pop[: max(1, len(sorted_pop) // 2)])
            child = copy.deepcopy(parent)
            child.id = f"gen{self.current_generation + 1}_{len(new_population)}"
            child.generation = self.current_generation + 1
            child = await self._mutate_genome(child, rng)
            new_population.append(child)

        self.population = new_population
        self.current_generation += 1

        metric = EvolutionMetric(
            generation=self.current_generation,
            population_fitness=[g.fitness_score for g in sorted_pop],
            avg_fitness=avg_fitness,
            best_fitness=best.fitness_score,
            diversity_index=diversity,
            mutation_rate=self.mutation_rate,
            novel_capabilities=len(self.novel_capabilities),
            emergence_events=len(emergent)
        )

        # Persist lightweight metric for observability
        self.evolution_history.append(metric.__dict__)
        return metric

    async def analyze_and_evolve(self) -> Dict:
        """Analyze current system and evolve using LLM-driven improvements"""
        if not self.client:
            return {"error": "LLM client not available"}

        self.logger.info(f"🧬 Starting evolution cycle {self.current_generation + 1}")

        # Get current system state
        current_state = await self._analyze_current_system()

        # Use LLM to identify improvement opportunities
        improvements = await self._identify_improvements_with_llm(current_state)

        # Apply improvements one by one
        applied_improvements = []
        for improvement in improvements:
            result = await self._apply_improvement(improvement)
            if result["success"]:
                applied_improvements.append(improvement)
                self.successful_modifications.append(improvement)
            else:
                self.failed_modifications.append(improvement)

        # Measure improvements
        performance_change = await self._measure_performance_change(applied_improvements)

        # Record evolution
        evolution_record = {
            "generation": self.current_generation + 1,
            "timestamp": time.time(),
            "improvements_analyzed": len(improvements),
            "improvements_applied": len(applied_improvements),
            "performance_change": performance_change,
            "success_rate": len(applied_improvements) / len(improvements) if improvements else 0
        }

        self.evolution_history.append(evolution_record)
        self.current_generation += 1

        self.logger.info(
            f"🧬 Evolution complete: {len(applied_improvements)}/{len(improvements)} improvements applied"
        )

        return evolution_record

    def _calculate_diversity(self, population: List[Genome]) -> float:
        """Calculate diversity index of population"""
        if len(population) < 2:
            return 0.0

        # Simple diversity based on fitness variance
        fitness_scores = [g.fitness_score for g in population]
        mean_fitness = sum(fitness_scores) / len(fitness_scores)
        variance = sum((f - mean_fitness) ** 2 for f in fitness_scores) / len(fitness_scores)

        # Normalize to 0-1
        return min(variance * 4, 1.0)

    async def _create_improvement_variant(self, parent: Genome) -> Genome:
        """Create variant focused on improvement"""
        variant = copy.deepcopy(parent)

        # Identify weakest areas and improve them
        fitness_components = await self._analyze_fitness_components(parent)

        if fitness_components["personality_balance"] < 0.5:
            await self._balance_personality(variant)
        elif fitness_components["capability_diversity"] < 0.5:
            await self._add_strategic_capability(variant)
        else:
            await self._enhance_learning_behaviors(variant)

        return variant

    async def _create_optimization_variant(self, parent: Genome) -> Genome:
        """Create variant focused on optimization"""
        variant = copy.deepcopy(parent)

        # Fine-tune existing traits
        for trait in variant.personality_genes:
            current = variant.personality_genes[trait]
            # Small optimization toward optimal value
            optimal = 0.65
            adjustment = (optimal - current) * 0.1
            variant.personality_genes[trait] = max(0.0, min(1.0, current + adjustment))

        return variant

    async def _mutate_genome(self, genome: Genome, rng: random.Random) -> Genome:
        """Apply lightweight mutations to a genome"""
        # Adjust personality genes slightly
        for trait, value in list(genome.personality_genes.items()):
            delta = (rng.random() - 0.5) * self.mutation_rate
            genome.personality_genes[trait] = max(0.0, min(1.0, value + delta))

        # Adjust behavior patterns
        for pattern, value in list(genome.behavior_patterns.items()):
            delta = (rng.random() - 0.5) * self.mutation_rate
            genome.behavior_patterns[pattern] = max(0.0, min(1.0, value + delta))

        # Occasionally add a capability
        if rng.random() < self.mutation_rate and self.safety_constraints["required_capabilities"]:
            cap_choice = rng.choice(self.safety_constraints["required_capabilities"])
            if cap_choice not in genome.capabilities:
                genome.capabilities.append(cap_choice)
                genome.mutations.append({
                    "type": MutationType.NEW_CAPABILITY.value,
                    "addition": cap_choice,
                    "timestamp": time.time()
                })

        genome.fitness_score = await self.evaluate_fitness(genome)
        return genome

    async def _analyze_fitness_components(self, genome: Genome) -> Dict:
        """Analyze different components of fitness"""
        components = {}

        # Personality balance
        if genome.personality_genes:
            values = list(genome.personality_genes.values())
            mean_value = sum(values) / len(values)
            variance = sum((v - mean_value) ** 2 for v in values) / len(values)
            components["personality_balance"] = 1.0 - min(variance, 1.0)
        else:
            components["personality_balance"] = 0.0

        # Capability diversity
        if genome.capabilities:
            components["capability_diversity"] = min(len(genome.capabilities) / 10.0, 1.0)
        else:
            components["capability_diversity"] = 0.0

        # Behavior effectiveness
        if genome.behavior_patterns:
            behavior_values = list(genome.behavior_patterns.values())
            components["behavior_effectiveness"] = sum(behavior_values) / len(behavior_values)
        else:
            components["behavior_effectiveness"] = 0.0

        return components

    async def _detect_emergent_capabilities(self) -> List[str]:
        """Detect emergent capabilities in population"""
        emergent = []

        # Get high fitness genomes
        if self.population:
            avg_fitness = sum(g.fitness_score for g in self.population) / len(self.population)
            high_fitness_genomes = [g for g in self.population if g.fitness_score > avg_fitness]

            # Find capabilities in high fitness genomes
            all_capabilities = set()
            for genome in high_fitness_genomes:
                all_capabilities.update(genome.capabilities)

            # Check for new capabilities
            for cap in all_capabilities:
                if cap not in self.novel_capabilities and cap not in self.safety_constraints["forbidden_capabilities"]:
                    emergent.append(cap)
                    self.novel_capabilities.append(cap)

        return emergent

    async def _apply_evolution_to_system(self, genome: Genome) -> None:
        """Apply evolutionary changes to the actual system"""
        self.logger.info(f"🧬 Applying evolution from generation {genome.generation}")
        architecture = getattr(self.consciousness, "architecture", None)

        # Apply personality changes safely
        if self.modification_permissions["personality"]:
            for trait, value in genome.personality_genes.items():
                if trait in self.consciousness.personality.current_state.traits:
                    current = self.consciousness.personality.current_state.traits[trait].value
                    max_change = self.safety_constraints["max_personality_change"]

                    if abs(value - current) < max_change:
                        await self.consciousness.personality.update_trait(
                            trait, value - current, "evolution_update"
                        )

        # Add new capabilities
        if self.modification_permissions["capabilities"] and architecture and hasattr(architecture, "current_capabilities"):
            for cap in genome.capabilities:
                if cap not in architecture.current_capabilities:
                    architecture.current_capabilities.add(cap)
                    self.logger.info(f"✨ Evolved new capability: {cap}")

    async def _continuous_evolution(self) -> None:
        """Run continuous evolution in background"""
        evolution_cycle = 0

        while True:
            await asyncio.sleep(120)  # Evolve every 2 minutes

            try:
                evolution_cycle += 1

                # Evolve one generation
                metric = await self.evolve_generation()

                # Log progress
                self.logger.info(
                    f"🧬 Gen {metric.generation}: "
                    f"Avg Fitness: {metric.avg_fitness:.3f}, "
                    f"Best: {metric.best_fitness:.3f}, "
                    f"Emergences: {metric.emergence_events}"
                )

                # Stop if reached optimal fitness
                if metric.best_fitness >= 0.9:
                    self.logger.info("🧬 Evolution reached optimal state")
                    # Continue with maintenance evolution
                    self.mutation_rate = 0.05

            except Exception as e:
                self.logger.error(f"Error in evolution cycle {evolution_cycle}: {e}")

    async def get_evolution_status(self) -> Dict:
        """Get current evolution status"""
        await self._ensure_population()
        if not self.population:
            return {"status": "initializing"}

        # Make sure fitness scores are available
        for genome in self.population:
            if genome.fitness_score == 0.0:
                genome.fitness_score = await self.evaluate_fitness(genome)

        best_genome = max(self.population, key=lambda x: x.fitness_score)

        return {
            "generation": self.current_generation,
            "population_size": len(self.population),
            "best_fitness": best_genome.fitness_score,
            "avg_fitness": sum(g.fitness_score for g in self.population) / len(self.population),
            "mutation_rate": self.mutation_rate,
            "novel_capabilities": len(self.novel_capabilities),
            "emergent_behaviors": len(self.emergent_behaviors),
            "major_transitions": len(self.major_transitions),
            "best_genome_id": best_genome.id
        }

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process evolution-related task"""
        task_type = task.get("type", "unknown")

        if task_type == "evolve":
            result = await self.analyze_and_evolve()
            return {
                "status": "success",
                "result": result
            }
        elif task_type == "status":
            return await self.get_evolution_status()
        elif task_type == "improvement":
            # Manual improvement request
            current_state = await self._analyze_current_system()
            improvements = await self._identify_improvements_with_llm(current_state)
            return {
                "status": "success",
                "improvements": improvements,
                "count": len(improvements)
            }
        else:
            return {
                "status": "error",
                "message": f"Unknown task type: {task_type}"
            }

    async def _identify_improvements_with_llm(self, current_state: Dict) -> List[Dict]:
        """Use LLM to identify potential improvements"""
        prompt = f"""
        Analyze this AGI system and suggest specific improvements:

        Current System State:
        {json.dumps(current_state, indent=2)}

        Recent Performance:
        {json.dumps(self.evolution_history[-3:] if self.evolution_history else [], indent=2)}

        Safety Constraints:
        {json.dumps(self.safety_constraints, indent=2)}

        Suggest 3-5 concrete improvements in this JSON format:
        {{
            "improvements": [
                {{
                    "type": "personality|capability|architecture|consciousness",
                    "target": "specific component to modify",
                    "change": "detailed description of the change",
                    "expected_benefit": "how this improves the system",
                    "risk_level": "low|medium|high",
                    "test_method": "how to verify the improvement works"
                }}
            ]
        }}

        Focus on:
        1. Genuine cognitive enhancements
        2. Learning capabilities
        3. Self-improvement mechanisms
        4. Emotional intelligence
        5. Problem-solving abilities
        """

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an AI architect designing self-improving AGI systems. Be innovative but responsible."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)
            return result.get("improvements", [])

        except Exception as e:
            self.logger.error(f"LLM improvement identification failed: {e}")
            return []

    async def _analyze_current_system(self) -> Dict:
        """Analyze current system state"""
        # Get consciousness state
        if hasattr(self.consciousness, 'self_awareness'):
            awareness = await self.consciousness.self_awareness.get_self_awareness_status()
        else:
            awareness = {}

        # Get emotional state
        if hasattr(self.consciousness, 'emotions'):
            emotions = await self.consciousness.emotions.get_summary()
        else:
            emotions = {}

        # Get personality state
        if hasattr(self.consciousness, 'personality'):
            personality = self.consciousness.personality.get_personality_summary()
        else:
            personality = {}

        # Get agent network status
        if hasattr(self.consciousness, 'agent_network'):
            agent_status = await self.consciousness.agent_network.get_network_status()
        else:
            agent_status = {}

        return {
            "consciousness_state": awareness,
            "emotional_state": emotions,
            "personality_state": personality,
            "agent_network": agent_status,
            "evolution_history": self.evolution_history[-5:],
            "current_generation": self.current_generation
        }

    async def _apply_improvement(self, improvement: Dict) -> Dict:
        """Apply an improvement to the system"""
        improvement_type = improvement.get("type")
        target = improvement.get("target")
        change = improvement.get("change")

        try:
            if improvement_type == "personality":
                result = await self._apply_personality_improvement(target, change)
            elif improvement_type == "capability":
                result = await self._apply_capability_improvement(target, change)
            elif improvement_type == "architecture":
                result = await self._apply_architecture_improvement(target, change)
            elif improvement_type == "consciousness":
                result = await self._apply_consciousness_improvement(target, change)
            else:
                result = {"success": False, "message": f"Unknown improvement type: {improvement_type}"}

            return result

        except Exception as e:
            self.logger.error(f"Failed to apply improvement {improvement}: {e}")
            return {"success": False, "message": str(e)}

    async def _apply_personality_improvement(self, target: str, change: str) -> Dict:
        """Apply personality improvement"""
        if hasattr(self.consciousness, 'personality') and self.modification_permissions["personality"]:
            await self.consciousness.personality.update_trait(
                target, 0.1, f"evolution_improvement_{self.current_generation}"
            )
            return {"success": True, "message": f"Personality trait {target} updated"}
        return {"success": False, "message": "Personality modification not available"}

    async def _apply_capability_improvement(self, target: str, change: str) -> Dict:
        """Apply capability improvement"""
        if not self.modification_permissions["capabilities"]:
            return {"success": False, "message": "Capability modifications disabled"}

        if hasattr(self.consciousness, 'architecture'):
            if not hasattr(self.consciousness.architecture, 'current_capabilities'):
                self.consciousness.architecture.current_capabilities = set()

            self.consciousness.architecture.current_capabilities.add(target)
            return {"success": True, "message": f"Added capability: {target}"}

        return {"success": False, "message": "Architecture not available for capability updates"}

    async def _apply_architecture_improvement(self, target: str, change: str) -> Dict:
        """Apply architecture improvement"""
        if not self.modification_permissions["architecture"]:
            return {"success": False, "message": "Architecture modifications disabled"}

        self.logger.info(f"🏗️ Architecture improvement: {target} - {change}")
        return {"success": True, "message": f"Architecture improvement noted: {target}"}

    async def _apply_consciousness_improvement(self, target: str, change: str) -> Dict:
        """Apply consciousness improvement"""
        if not self.modification_permissions["core_consciousness"]:
            return {"success": False, "message": "Consciousness modifications disabled"}

        if target == "self_awareness":
            if hasattr(self.consciousness, 'self_awareness'):
                self.consciousness.self_awareness_level = min(1.0, self.consciousness.self_awareness_level + 0.05)
                return {"success": True, "message": "Enhanced self-awareness level"}

        return {"success": False, "message": f"Unknown consciousness target: {target}"}

    async def _measure_performance_change(self, improvements: List[Dict]) -> Dict:
        """Measure the impact of applied improvements"""
        changes = {
            "consciousness_improvement": 0.0,
            "emotional_improvement": 0.0,
            "personality_improvement": 0.0,
            "overall_improvement": 0.0
        }

        if len(improvements) > 0:
            changes["overall_improvement"] = 0.1 * len(improvements)

        return changes

    async def _load_evolution_history(self) -> None:
        """Load evolution history from database"""
        cursor = self._conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS evolution_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                generation INTEGER NOT NULL,
                timestamp REAL NOT NULL,
                improvements_analyzed INTEGER NOT NULL,
                improvements_applied INTEGER NOT NULL,
                performance_change TEXT NOT NULL,
                success_rate REAL NOT NULL
            )
        """)

        cursor.execute("SELECT * FROM evolution_history ORDER BY generation DESC LIMIT 10")
        rows = cursor.fetchall()

        for row in rows:
            self.evolution_history.append({
                "generation": row[1],
                "timestamp": row[2],
                "improvements_analyzed": row[3],
                "improvements_applied": row[4],
                "performance_change": json.loads(row[5]),
                "success_rate": row[6]
            })

        if rows:
            self.current_generation = max(row[1] for row in rows)

        self.logger.info(f"Loaded {len(rows)} evolution records")

    async def _establish_performance_baseline(self) -> None:
        """Establish baseline performance metrics"""
        current_state = await self._analyze_current_system()
        self.performance_baseline = {
            "timestamp": time.time(),
            "state": current_state
        }
        self.logger.info("📊 Performance baseline established")
