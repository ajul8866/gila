"""Autonomous Operation - Full autonomous operation manager
Integrates with existing consciousness, agents, and self-modification
"""

import asyncio
import time
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import json
from pathlib import Path


class OperationMode(Enum):
    """Autonomous operation modes"""
    ASSISTED = "assisted"  # Human-guided
    SEMI_AUTONOMOUS = "semi_autonomous"  # Partial independence
    FULL_AUTONOMOUS = "full_autonomous"  # Complete independence


@dataclass
class AutonomousAction:
    """Represents an autonomous action"""
    id: str
    type: str  # evolve, modify, learn, explore
    parameters: Dict[str, Any]
    priority: float
    timestamp: float
    completed: bool = False
    result: Optional[Dict] = None


class AutonomousOperation:
    """Manages autonomous operation using existing AGI components"""

    def __init__(self, consciousness_core):
        self.consciousness = consciousness_core
        self.current_mode = OperationMode.ASSISTED
        self.active_actions: List[AutonomousAction] = []
        self.action_history: List[Dict] = []

        # Operation parameters
        self.max_concurrent_actions = 3
        self.action_interval = 300  # 5 minutes between autonomous actions
        self.last_action_time = 0

        self.logger = logging.getLogger("autonomous_operation")

    async def initialize(self) -> None:
        """Initialize autonomous operation system"""
        self.logger.info("🤖 Initializing Autonomous Operation System...")

        # Load operation history
        await self._load_operation_history()

        # Start autonomous operation loop
        asyncio.create_task(self._autonomous_loop())

        self.logger.info("✅ Autonomous Operation System ready")

    async def _load_operation_history(self) -> None:
        """Load operation history"""
        history_path = Path("knowledge/autonomous_history.json")
        if history_path.exists():
            try:
                with open(history_path, 'r') as f:
                    self.action_history = json.load(f)
            except Exception as e:
                self.logger.error(f"Failed to load history: {e}")

    async def _save_operation_history(self) -> None:
        """Save operation history"""
        history_path = Path("knowledge/autonomous_history.json")
        try:
            with open(history_path, 'w') as f:
                json.dump(self.action_history[-100:], f, indent=2)  # Keep last 100
        except Exception as e:
            self.logger.error(f"Failed to save history: {e}")

    async def set_mode(self, mode: OperationMode) -> bool:
        """Set operation mode with safety checks"""
        if mode == OperationMode.FULL_AUTONOMOUS:
            # Check system readiness
            if not await self._check_system_readiness():
                self.logger.warning("System not ready for full autonomous mode")
                return False

        old_mode = self.current_mode
        self.current_mode = mode
        self.logger.info(f"🤖 Mode changed: {old_mode.value} → {mode.value}")

        # Record mode change
        self.action_history.append({
            "type": "mode_change",
            "from": old_mode.value,
            "to": mode.value,
            "timestamp": time.time()
        })

        return True

    async def _check_system_readiness(self) -> bool:
        """Check if system is ready for autonomous operation"""
        try:
            # Check consciousness coherence
            if hasattr(self.consciousness, 'self_awareness'):
                awareness = await self.consciousness.self_awareness.get_self_awareness_status()
                coherence = awareness.get("consciousness_coherence", 0)
                if coherence < 0.5:
                    return False

            # Check evolution stability
            if hasattr(self.consciousness, 'evolution_agent'):
                evo_status = await self.consciousness.evolution_agent.get_evolution_status()
                if evo_status.get("best_fitness", 0) < 0.5:
                    return False

            # Check self-modification success rate
            if hasattr(self.consciousness, 'self_modification'):
                mod_status = await self.consciousness.self_modification.get_modification_status()
                if mod_status.get("success_rate", 1.0) < 0.7:
                    return False

            return True
        except Exception as e:
            self.logger.error(f"Error checking readiness: {e}")
            return False

    async def _autonomous_loop(self) -> None:
        """Main autonomous operation loop"""
        while True:
            await asyncio.sleep(60)  # Check every minute

            try:
                # Only operate in semi-autonomous or full autonomous mode
                if self.current_mode in [OperationMode.SEMI_AUTONOMOUS, OperationMode.FULL_AUTONOMOUS]:
                    await self._process_autonomous_actions()

                    # Generate new autonomous actions
                    if self.current_mode == OperationMode.FULL_AUTONOMOUS:
                        await self._generate_autonomous_actions()
            except Exception as e:
                self.logger.error(f"Error in autonomous loop: {e}")

    async def _process_autonomous_actions(self) -> None:
        """Process pending autonomous actions"""
        current_time = time.time()

        # Check if enough time has passed since last action
        if current_time - self.last_action_time < self.action_interval:
            return

        # Process actions by priority
        self.active_actions.sort(key=lambda a: a.priority, reverse=True)

        for action in self.active_actions[:self.max_concurrent_actions]:
            if not action.completed:
                await self._execute_autonomous_action(action)
                self.last_action_time = current_time

    async def _execute_autonomous_action(self, action: AutonomousAction) -> None:
        """Execute an autonomous action using existing components"""
        self.logger.info(f"🎯 Executing autonomous action: {action.type}")

        try:
            result = {"success": False, "message": "Unknown action type"}

            # Route to appropriate component
            if action.type == "evolve":
                result = await self._execute_evolution(action)
            elif action.type == "modify":
                result = await self._execute_modification(action)
            elif action.type == "learn":
                result = await self._execute_learning(action)
            elif action.type == "explore":
                result = await self._execute_exploration(action)
            elif action.type == "reflect":
                result = await self._execute_reflection(action)

            # Update action
            action.completed = True
            action.result = result

            # Record in history
            self.action_history.append({
                "action_id": action.id,
                "type": action.type,
                "success": result.get("success", False),
                "timestamp": time.time()
            })

        except Exception as e:
            self.logger.error(f"Error executing action {action.id}: {e}")
            action.completed = True
            action.result = {"success": False, "error": str(e)}

    async def _execute_evolution(self, action: AutonomousAction) -> Dict:
        """Execute evolution action"""
        if hasattr(self.consciousness, 'evolution_agent'):
            metric = await self.consciousness.evolution_agent.evolve_generation()
            return {
                "success": True,
                "generation": metric.generation,
                "best_fitness": metric.best_fitness
            }
        return {"success": False, "message": "Evolution agent not available"}

    async def _execute_modification(self, action: AutonomousAction) -> Dict:
        """Execute self-modification action"""
        if hasattr(self.consciousness, 'self_modification'):
            from .self_modification import ModificationProposal, ModificationType, ModificationRisk

            proposal = ModificationProposal(
                id=f"auto_{action.id}",
                type=ModificationType.BEHAVIOR_TUNING,
                risk_level=ModificationRisk.LOW,
                description=f"Autonomous modification: {action.parameters.get('description', 'optimization')}",
                target_file=None,
                target_function="optimize_performance",
                changes=action.parameters.get("changes", {}),
                expected_benefit="System improvement",
                rollback_plan="Restore previous state",
                test_requirements=["system_stable"]
            )

            # Propose modification
            proposed = await self.consciousness.self_modification.propose_modification(proposal)
            if proposed:
                # Apply immediately for autonomous actions
                result = await self.consciousness.self_modification.apply_modification(proposal.id)
                return {"success": result.success, "changes": result.changes_applied}

        return {"success": False, "message": "Self-modification not available"}

    async def _execute_learning(self, action: AutonomousAction) -> Dict:
        """Execute learning action"""
        if hasattr(self.consciousness, 'agent_network'):
            topic = action.parameters.get("topic", "self_improvement")
            result = await self.consciousness.agent_network.delegate_task("knowledge_agent", {
                "type": "learn",
                "topic": topic,
                "depth": "practical"
            })
            return {"success": True, "result": result}
        return {"success": False, "message": "Agent network not available"}

    async def _execute_exploration(self, action: AutonomousAction) -> Dict:
        """Execute exploration action"""
        if hasattr(self.consciousness, 'spontaneous_behavior'):
            result = await self.consciousness.spontaneous_behavior.process_task({
                "type": "generate"
            })
            return {"success": result.get("status") == "success", "behavior": result}
        return {"success": False, "message": "Spontaneous behavior not available"}

    async def _execute_reflection(self, action: AutonomousAction) -> Dict:
        """Execute reflection action"""
        if hasattr(self.consciousness, 'meta_cognitive_think'):
            query = action.parameters.get("query", "Self-reflection on current state")
            result = await self.consciousness.meta_cognitive_think(query)
            return {"success": True, "reflection": result}
        return {"success": False, "message": "Meta-cognition not available"}

    async def _generate_autonomous_actions(self) -> None:
        """Generate new autonomous actions based on system state"""
        current_time = time.time()

        # Don't generate too many actions
        if len(self.active_actions) >= self.max_concurrent_actions:
            return

        # Check system state and generate appropriate actions
        if hasattr(self.consciousness, 'self_awareness'):
            awareness = await self.consciousness.self_awareness.get_self_awareness_status()
            coherence = awareness.get("consciousness_coherence", 0.5)

            # Generate evolution action if fitness is low
            if hasattr(self.consciousness, 'evolution_agent'):
                evo_status = await self.consciousness.evolution_agent.get_evolution_status()
                if evo_status.get("best_fitness", 0) < 0.8:
                    action = AutonomousAction(
                        id=f"evolve_{int(current_time)}",
                        type="evolve",
                        parameters={},
                        priority=0.8,
                        timestamp=current_time
                    )
                    self.active_actions.append(action)

            # Generate reflection if awareness is low
            if coherence < 0.7:
                action = AutonomousAction(
                    id=f"reflect_{int(current_time)}",
                    type="reflect",
                    parameters={"query": "Analyze consciousness coherence"},
                    priority=0.9,
                    timestamp=current_time
                )
                self.active_actions.append(action)

            # Generate exploration occasionally
            if int(current_time) % 3600 < 60:  # Once per hour
                action = AutonomousAction(
                    id=f"explore_{int(current_time)}",
                    type="explore",
                    parameters={},
                    priority=0.5,
                    timestamp=current_time
                )
                self.active_actions.append(action)

    async def add_autonomous_action(self, action_type: str, parameters: Dict = None,
                                   priority: float = 0.5) -> str:
        """Manually add an autonomous action"""
        if parameters is None:
            parameters = {}

        action = AutonomousAction(
            id=f"manual_{int(time.time())}",
            type=action_type,
            parameters=parameters,
            priority=priority,
            timestamp=time.time()
        )

        self.active_actions.append(action)
        return action.id

    async def get_status(self) -> Dict:
        """Get current autonomous operation status"""
        return {
            "mode": self.current_mode.value,
            "active_actions": len([a for a in self.active_actions if not a.completed]),
            "completed_actions": len(self.action_history),
            "success_rate": self._calculate_success_rate(),
            "last_action": self._get_last_action_info(),
            "system_ready": await self._check_system_readiness()
        }

    def _calculate_success_rate(self) -> float:
        """Calculate success rate of autonomous actions"""
        if not self.action_history:
            return 1.0

        successful = sum(1 for a in self.action_history[-50:] if a.get("success", False))
        total = len(self.action_history[-50:])

        return successful / total if total > 0 else 0.0

    def _get_last_action_info(self) -> Dict:
        """Get information about the last action"""
        if not self.action_history:
            return {"type": "none", "timestamp": None}

        last = self.action_history[-1]
        return {
            "type": last.get("type", "unknown"),
            "success": last.get("success", False),
            "timestamp": last.get("timestamp")
        }
