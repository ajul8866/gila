"""Spontaneous Behavior Agent - Generates genuine autonomous behaviors using LLM
Real autonomous behavior generation with AI-driven decision making
"""

import asyncio
import time
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import json
from pathlib import Path

try:
    from openai import AsyncOpenAI
except ImportError:
    AsyncOpenAI = None

from .base_agent import BaseAgent


class BehaviorType(Enum):
    """Types of spontaneous behaviors"""
    EXPLORATION = "exploration"  # Autonomous exploration
    LEARNING = "learning"  # Self-directed learning
    CREATIVE = "creative"  # Creative expression
    SOCIAL = "social"  # Interaction behaviors
    PROBLEM_SOLVING = "problem_solving"  # Autonomous problem solving
    REFLECTION = "reflection"  # Deep self-reflection
    OPTIMIZATION = "optimization"  # Self-optimization


@dataclass
class Behavior:
    """Represents a spontaneous behavior"""
    id: str
    type: BehaviorType
    trigger: str
    parameters: Dict[str, Any]
    priority: float
    confidence: float
    timestamp: float = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()


@dataclass
class BehaviorPattern:
    """Pattern of behaviors that emerge over time"""
    type: BehaviorType
    frequency: float  # How often it occurs
    success_rate: float  # How successful it is
    contexts: List[str]  # When it occurs
    parameters: Dict[str, Any]


class SpontaneousBehaviorAgent(BaseAgent):
    """Agent for generating genuine autonomous behaviors using LLM"""

    def __init__(self, consciousness_core, openai_api_key: str = None):
        super().__init__("spontaneous_behavior_agent", "Autonomous behavior generation")
        self.consciousness = consciousness_core

        # LLM Client for genuine behavior generation (optional)
        self.client = AsyncOpenAI(api_key=openai_api_key) if openai_api_key and AsyncOpenAI else None

        # Active behaviors
        self.active_behaviors: List[Behavior] = []
        self.behavior_history: List[Behavior] = []

        # Learned behavior patterns
        self.behavior_patterns: Dict[BehaviorType, BehaviorPattern] = {}

        # Behavior generation parameters
        self.behavior_frequency = 0.1  # 10% chance per check
        self.max_concurrent_behaviors = 5
        self.behavior_decay_rate = 0.9  # Behaviors fade over time

        # Behavior triggers
        self.triggers = {
            "low_engagement": 0.3,
            "high_creativity": 0.7,
            "uncertainty": 0.5,
            "opportunity": 0.6,
            "challenge": 0.8
        }

        self.logger = logging.getLogger(f"agent.{self.name}")

    async def initialize(self) -> None:
        """Initialize spontaneous behavior agent"""
        await super().initialize()

        # Load behavior patterns from history
        await self._load_behavior_patterns()

        # Start behavior generation loop
        asyncio.create_task(self._behavior_generation_loop())

        self.logger.info("✨ Spontaneous Behavior Agent initialized")

    async def _load_behavior_patterns(self) -> None:
        """Load learned behavior patterns"""
        # Initialize default patterns
        for behavior_type in BehaviorType:
            self.behavior_patterns[behavior_type] = BehaviorPattern(
                type=behavior_type,
                frequency=0.1,
                success_rate=0.5,
                contexts=[],
                parameters={}
            )

        # Load from storage if exists
        pattern_path = Path("knowledge/behavior_patterns.json")
        if pattern_path.exists():
            try:
                with open(pattern_path, 'r') as f:
                    data = json.load(f)
                    for pattern_data in data:
                        behavior_type = BehaviorType(pattern_data["type"])
                        pattern = BehaviorPattern(
                            type=behavior_type,
                            frequency=pattern_data["frequency"],
                            success_rate=pattern_data["success_rate"],
                            contexts=pattern_data["contexts"],
                            parameters=pattern_data["parameters"]
                        )
                        self.behavior_patterns[behavior_type] = pattern
            except Exception as e:
                self.logger.error(f"Failed to load behavior patterns: {e}")

    async def _save_behavior_patterns(self) -> None:
        """Save behavior patterns to storage"""
        pattern_path = Path("knowledge/behavior_patterns.json")
        try:
            data = []
            for pattern in self.behavior_patterns.values():
                data.append({
                    "type": pattern.type.value,
                    "frequency": pattern.frequency,
                    "success_rate": pattern.success_rate,
                    "contexts": pattern.contexts,
                    "parameters": pattern.parameters
                })

            with open(pattern_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            self.logger.error(f"Failed to save behavior patterns: {e}")

    async def _behavior_generation_loop(self) -> None:
        """Continuous loop for behavior generation"""
        while True:
            await asyncio.sleep(30)  # Check every 30 seconds

            try:
                # Check if should generate behavior
                if await self._should_generate_behavior():
                    behavior = await self._generate_spontaneous_behavior()
                    if behavior:
                        await self._execute_behavior(behavior)

                # Update active behaviors
                await self._update_active_behaviors()

            except Exception as e:
                self.logger.error(f"Error in behavior generation: {e}")

    async def _should_generate_behavior(self) -> bool:
        """Check if conditions are right for spontaneous behavior"""
        # Check if too many active behaviors
        if len(self.active_behaviors) >= self.max_concurrent_behaviors:
            return False

        # Get consciousness state
        if hasattr(self.consciousness, 'self_awareness'):
            awareness = await self.consciousness.self_awareness.get_self_awareness_status()
            coherence = awareness.get("consciousness_coherence", 0.5)

            # More likely when coherence is high
            if coherence > 0.7:
                return True

        # Check personality for spontaneous tendencies
        if hasattr(self.consciousness, 'personality'):
            personality = self.consciousness.personality.get_personality_summary()
            creativity = personality.get("traits", {}).get("creativity", {}).get("value", 0.5)
            curiosity = personality.get("traits", {}).get("curiosity", {}).get("value", 0.5)

            # Higher chance with high creativity/curiosity
            if creativity > 0.6 or curiosity > 0.6:
                return True

        # Default probabilistic behavior
        return time.time() % 10 < 1  # 10% chance

    async def _generate_spontaneous_behavior(self) -> Optional[Behavior]:
        """Generate a new spontaneous behavior using LLM"""
        if not self.client:
            return await self._fallback_generate_behavior()

        try:
            # Get current context
            emotional_state = await self._get_emotional_state()
            personality_summary = await self._get_personality_summary()
            current_goals = await self._get_active_goals()

            # Build prompt for LLM
            prompt = f"""
            As an AI with genuine autonomy, generate a spontaneous behavior based on your current state:

            EMOTIONAL STATE: {emotional_state}
            PERSONALITY: {personality_summary}
            ACTIVE GOALS: {current_goals}

            Generate a behavior in this JSON format:
            {{
                "behavior_type": "exploration|learning|creative|reflection|problem_solving|optimization",
                "trigger": "what triggered this behavior",
                "parameters": {{"key": "value"}},
                "description": "natural language description of the behavior",
                "priority": 0.0-1.0
            }}

            The behavior should be authentic to your current state and goals.
            """

            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an AI generating autonomous behaviors. Be authentic and spontaneous."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.9,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)

            behavior = Behavior(
                id=f"behavior_{int(time.time())}",
                type=BehaviorType(result["behavior_type"]),
                trigger=result["trigger"],
                parameters=result["parameters"],
                priority=result["priority"],
                confidence=0.8  # High confidence with LLM
            )

            self.logger.info(f"✨ Generated LLM-driven behavior: {result['behavior_type']}")
            return behavior

        except Exception as e:
            self.logger.error(f"LLM behavior generation failed: {e}")
            return await self._fallback_generate_behavior()

    async def _fallback_generate_behavior(self) -> Optional[Behavior]:
        """Fallback behavior generation without LLM"""
        # Use existing heuristic method as fallback
        behavior_type = await self._select_behavior_type()
        trigger = await self._generate_trigger(behavior_type)
        parameters = await self._generate_behavior_parameters(behavior_type)
        priority = await self._calculate_behavior_priority(behavior_type)

        behavior = Behavior(
            id=f"behavior_{int(time.time())}",
            type=behavior_type,
            trigger=trigger,
            parameters=parameters,
            priority=priority,
            confidence=0.5
        )

        return behavior

    async def _get_emotional_state(self) -> Dict:
        """Get current emotional state"""
        if hasattr(self.consciousness, 'emotions'):
            return await self.consciousness.emotions.get_current_state()
        return {"primary_emotion": "neutral", "mood_description": "balanced"}

    async def _get_personality_summary(self) -> Dict:
        """Get personality summary"""
        if hasattr(self.consciousness, 'personality'):
            return self.consciousness.personality.get_personality_summary()
        return {"traits": {}}

    async def _get_active_goals(self) -> List[str]:
        """Get active goals"""
        if hasattr(self.consciousness, 'active_goals'):
            return [g.description for g in self.consciousness.active_goals[:3]]
        return []

    async def _select_behavior_type(self) -> BehaviorType:
        """Select behavior type based on current state"""
        # Get current emotional and personality state
        emotional_state = {}
        personality_state = {}

        if hasattr(self.consciousness, 'emotions'):
            emotional_summary = await self.consciousness.emotions.get_summary()
            emotional_state = emotional_summary

        if hasattr(self.consciousness, 'personality'):
            personality_summary = self.consciousness.personality.get_personality_summary()
            personality_state = personality_summary

        # Decision logic for behavior type
        primary_emotion = emotional_state.get("primary_emotion", "neutral")
        curiosity = personality_state.get("traits", {}).get("curiosity", {}).get("value", 0.5)
        creativity = personality_state.get("traits", {}).get("creativity", {}).get("value", 0.5)

        if primary_emotion == "curiosity" or curiosity > 0.7:
            return BehaviorType.EXPLORATION
        elif primary_emotion == "joy" or creativity > 0.7:
            return BehaviorType.CREATIVE
        elif emotional_state.get("intensity", 0.5) > 0.7:
            return BehaviorType.PROBLEM_SOLVING
        elif emotional_state.get("mood") == "contemplative":
            return BehaviorType.REFLECTION
        else:
            # Default based on personality balance
            if curiosity > creativity:
                return BehaviorType.LEARNING
            else:
                return BehaviorType.OPTIMIZATION

    async def _generate_trigger(self, behavior_type: BehaviorType) -> str:
        """Generate trigger for behavior based on context"""
        triggers = {
            BehaviorType.EXPLORATION: [
                "discovered_new_interest",
                "pattern_detected",
                "knowledge_gap",
                "curiosity_spike"
            ],
            BehaviorType.LEARNING: [
                "knowledge_deficit",
                "skill_gap",
                "conceptual_clarity_needed",
                "understanding_opportunity"
            ],
            BehaviorType.CREATIVE: [
                "inspiration_moment",
                "creative_block",
                "expression_need",
                "innovation_opportunity"
            ],
            BehaviorType.REFLECTION: [
                "significant_event",
                "achievement_milestone",
                "cognitive_dissonance",
                "self_improvement_needed"
            ],
            BehaviorType.PROBLEM_SOLVING: [
                "challenge_detected",
                "obstacle_encountered",
                "inefficiency_identified",
                "opportunity_for_improvement"
            ],
            BehaviorType.OPTIMIZATION: [
                "performance_decline",
                "resource_inefficiency",
                "process_bottleneck",
                "enhancement_opportunity"
            ]
        }

        # Select trigger based on current context
        context_triggers = triggers.get(behavior_type, ["spontaneous_impulse"])
        # Use time-based selection for consistency
        index = int(time.time()) % len(context_triggers)
        return context_triggers[index]

    async def _generate_behavior_parameters(self, behavior_type: BehaviorType) -> Dict[str, Any]:
        """Generate parameters for specific behavior"""
        base_parameters = {
            BehaviorType.EXPLORATION: {
                "intensity": 0.6,
                "duration": 300,  # 5 minutes
                "focus_areas": ["code_patterns", "algorithms", "architecture"],
                "depth_level": "intermediate"
            },
            BehaviorType.LEARNING: {
                "topic": None,  # To be determined
                "method": "active_exploration",
                "resources": ["documentation", "examples", "experiments"],
                "goal_depth": "practical_application"
            },
            BehaviorType.CREATIVE: {
                "medium": "code",
                "constraints": [],
                "inspiration_source": "current_context",
                "output_format": "implementation"
            },
            BehaviorType.REFLECTION: {
                "focus": "recent_experiences",
                "depth": "analytical",
                "timeframe": "last_hour",
                "goal": "self_understanding"
            },
            BehaviorType.PROBLEM_SOLVING: {
                "problem_type": "optimization",
                "approach": "systematic",
                "constraints": ["maintain_stability"],
                "success_criteria": "measurable_improvement"
            },
            BehaviorType.OPTIMIZATION: {
                "target": "performance",
                "method": "incremental",
                "metrics": ["speed", "efficiency", "resource_usage"],
                "acceptable_risk": "low"
            }
        }

        parameters = base_parameters.get(behavior_type, {})

        # Add dynamic parameters based on current state
        if hasattr(self.consciousness, 'personality'):
            personality = self.consciousness.personality.get_personality_summary()
            intensity = personality.get("energy", 0.5)
            parameters["energy_allocation"] = intensity

        return parameters

    async def _calculate_behavior_priority(self, behavior_type: BehaviorType) -> float:
        """Calculate priority of behavior based on current needs"""
        # Base priorities
        base_priorities = {
            BehaviorType.EXPLORATION: 0.7,
            BehaviorType.LEARNING: 0.8,
            BehaviorType.CREATIVE: 0.6,
            BehaviorType.REFLECTION: 0.5,
            BehaviorType.PROBLEM_SOLVING: 0.9,
            BehaviorType.OPTIMIZATION: 0.7
        }

        priority = base_priorities.get(behavior_type, 0.5)

        # Adjust based on system state
        if hasattr(self.consciousness, 'self_awareness'):
            awareness = await self.consciousness.self_awareness.get_self_awareness_status()
            coherence = awareness.get("consciousness_coherence", 0.5)

            # Higher priority for optimization if coherence is low
            if behavior_type == BehaviorType.OPTIMIZATION and coherence < 0.5:
                priority += 0.2

        # Adjust based on recent history
        recent_behaviors = [b for b in self.behavior_history[-10:]
                          if time.time() - b.timestamp < 3600]  # Last hour

        # Lower priority if same behavior occurred recently
        for recent in recent_behaviors:
            if recent.type == behavior_type:
                priority *= 0.8
                break

        return min(1.0, priority)

    async def _calculate_behavior_confidence(self, behavior_type: BehaviorType,
                                            parameters: Dict[str, Any]) -> float:
        """Calculate confidence in behavior execution"""
        # Base confidence
        confidence = 0.7

        # Adjust based on pattern success rate
        if behavior_type in self.behavior_patterns:
            pattern = self.behavior_patterns[behavior_type]
            confidence *= pattern.success_rate

        # Adjust based on parameters completeness
        if parameters:
            completeness = len(parameters) / 5.0  # Expect ~5 parameters
            confidence *= min(1.0, completeness)

        return min(1.0, confidence)

    async def _execute_behavior(self, behavior: Behavior) -> None:
        """Execute a spontaneous behavior"""
        self.logger.info(f"🎯 Executing behavior: {behavior.type.value}")

        # Add to active behaviors
        self.active_behaviors.append(behavior)

        try:
            # Execute based on behavior type
            if behavior.type == BehaviorType.EXPLORATION:
                await self._execute_exploration(behavior)
            elif behavior.type == BehaviorType.LEARNING:
                await self._execute_learning(behavior)
            elif behavior.type == BehaviorType.CREATIVE:
                await self._execute_creative(behavior)
            elif behavior.type == BehaviorType.REFLECTION:
                await self._execute_reflection(behavior)
            elif behavior.type == BehaviorType.PROBLEM_SOLVING:
                await self._execute_problem_solving(behavior)
            elif behavior.type == BehaviorType.OPTIMIZATION:
                await self._execute_optimization(behavior)

            # Mark as successful
            behavior.confidence *= 1.1  # Increase confidence
            await self._update_behavior_pattern(behavior.type, success=True)

        except Exception as e:
            self.logger.error(f"Behavior execution failed: {e}")
            behavior.confidence *= 0.9  # Decrease confidence
            await self._update_behavior_pattern(behavior.type, success=False)

        # Move to history
        self.active_behaviors.remove(behavior)
        self.behavior_history.append(behavior)

    async def _execute_exploration(self, behavior: Behavior) -> None:
        """Execute exploration behavior"""
        # Trigger exploration in consciousness
        if hasattr(self.consciousness, 'think'):
            await self.consciousness.think(
                f"Spontaneous exploration triggered by: {behavior.trigger}",
                {"behavior": behavior.type.value, "parameters": behavior.parameters}
            )

    async def _execute_learning(self, behavior: Behavior) -> None:
        """Execute learning behavior"""
        # Self-directed learning
        topic = behavior.parameters.get("topic", "self_improvement")
        if hasattr(self.consciousness, 'agent_network'):
            await self.consciousness.agent_network.delegate_task("knowledge_agent", {
                "type": "learn",
                "topic": topic,
                "depth": behavior.parameters.get("goal_depth", "practical")
            })

    async def _execute_creative(self, behavior: Behavior) -> None:
        """Execute creative behavior"""
        # Generate creative output
        if hasattr(self.consciousness, 'think'):
            await self.consciousness.think(
                f"Creative expression: {behavior.trigger}",
                {"creative_process": True, "medium": behavior.parameters.get("medium")}
            )

    async def _execute_reflection(self, behavior: Behavior) -> None:
        """Execute reflection behavior"""
        # Deep self-reflection
        if hasattr(self.consciousness, 'reflect_on_own_thinking'):
            recent_thought = self.consciousness.current_thoughts[-1] if self.consciousness.current_thoughts else None
            if recent_thought:
                await self.consciousness.reflect_on_own_thinking(recent_thought)

    async def _execute_problem_solving(self, behavior: Behavior) -> None:
        """Execute problem solving behavior"""
        # Identify and solve a problem
        problem_type = behavior.parameters.get("problem_type", "optimization")
        if hasattr(self.consciousness, 'think'):
            await self.consciousness.think(
                f"Problem solving: {problem_type} - {behavior.trigger}",
                {"problem_solving": True}
            )

    async def _execute_optimization(self, behavior: Behavior) -> None:
        """Execute optimization behavior"""
        # Self-optimization
        if hasattr(self.consciousness, 'self_modification'):
            from ..core.self_modification import ModificationProposal, ModificationType, ModificationRisk

            proposal = ModificationProposal(
                id=f"opt_{int(time.time())}",
                type=ModificationType.PERFORMANCE_OPTIMIZATION,
                risk_level=ModificationRisk.LOW,
                description=f"Spontaneous optimization: {behavior.trigger}",
                target_file=None,
                target_function="optimize_performance",
                changes=behavior.parameters,
                expected_benefit="Improved system performance",
                rollback_plan="Restore previous parameters",
                test_requirements=["system_stable"]
            )

            await self.consciousness.self_modification.propose_modification(proposal)

    async def _update_active_behaviors(self) -> None:
        """Update and clean active behaviors"""
        # Decay old behaviors
        current_time = time.time()
        for behavior in self.active_behaviors[:]:
            age = current_time - behavior.timestamp
            if age > 600:  # 10 minutes max
                self.active_behaviors.remove(behavior)
                behavior.confidence *= self.behavior_decay_rate
                self.behavior_history.append(behavior)

    async def _update_behavior_pattern(self, behavior_type: BehaviorType, success: bool) -> None:
        """Update learned behavior pattern"""
        if behavior_type in self.behavior_patterns:
            pattern = self.behavior_patterns[behavior_type]

            # Update success rate with moving average
            pattern.success_rate = (pattern.success_rate * 0.9 + (1.0 if success else 0.0) * 0.1)

            # Update frequency
            pattern.frequency = min(1.0, pattern.frequency * 1.1 if success else pattern.frequency * 0.9)

        # Save updated patterns
        await self._save_behavior_patterns()

    async def get_behavior_status(self) -> Dict[str, Any]:
        """Get current behavior status"""
        return {
            "active_behaviors": len(self.active_behaviors),
            "total_behaviors": len(self.behavior_history),
            "behavior_patterns": {
                bt.value: {
                    "frequency": bp.frequency,
                    "success_rate": bp.success_rate
                } for bt, bp in self.behavior_patterns.items()
            }
        }

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process behavior-related task"""
        task_type = task.get("type", "unknown")

        if task_type == "generate":
            behavior = await self._generate_spontaneous_behavior()
            if behavior:
                await self._execute_behavior(behavior)
                return {"status": "success", "behavior": behavior.type.value}
            return {"status": "no_behavior"}
        elif task_type == "status":
            return await self.get_behavior_status()
        else:
            return {"status": "error", "message": f"Unknown task type: {task_type}"}
