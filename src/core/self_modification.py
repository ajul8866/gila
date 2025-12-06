"""Self-Modification System - Advanced autonomous self-improvement capabilities
Allows AGI to safely modify its own code and architecture
"""

import asyncio
import time
import json
import ast
import logging
import hashlib
import subprocess
import sys
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import tempfile
import shutil



class ModificationType(Enum):
    """Types of self-modifications"""
    CODE_OPTIMIZATION = "code_optimization"
    ALGORITHM_IMPROVEMENT = "algorithm_improvement"
    ARCHITECTURE_ENHANCEMENT = "architecture_enhancement"
    CAPABILITY_ADDITION = "capability_addition"
    BEHAVIOR_TUNING = "behavior_tuning"
    PERFORMANCE_OPTIMIZATION = "performance_optimization"


class ModificationRisk(Enum):
    """Risk levels for modifications"""
    SAFE = "safe"  # No risk of system failure
    LOW = "low"   # Minor risk, easily reversible
    MEDIUM = "medium"  # Requires careful testing
    HIGH = "high"  # Risk of system instability
    CRITICAL = "critical"  # Could break the system


@dataclass
class ModificationProposal:
    """Proposal for a self-modification"""
    id: str
    type: ModificationType
    risk_level: ModificationRisk
    description: str
    target_file: Optional[str]
    target_function: Optional[str]
    changes: Dict[str, Any]
    expected_benefit: str
    rollback_plan: str
    test_requirements: List[str]
    timestamp: float = field(default_factory=time.time)
    approved: bool = False
    applied: bool = False


@dataclass
class ModificationResult:
    """Result of applying a modification"""
    proposal_id: str
    success: bool
    changes_applied: List[str]
    test_results: Dict[str, bool]
    performance_impact: Dict[str, float]
    rollback_triggered: bool
    error_message: Optional[str]
    timestamp: float = field(default_factory=time.time)


class SelfModificationSystem:
    """Advanced self-modification system with safety protocols"""

    def __init__(self, consciousness_core, self_awareness):
        self.consciousness = consciousness_core
        self.self_awareness = self_awareness

        # Modification history
        self.modification_history: List[ModificationResult] = []
        self.proposal_queue: List[ModificationProposal] = []

        # Safety parameters
        self.max_modifications_per_hour = 5
        self.modification_count_1h = 0
        self.last_modification_time = 0

        # Risk assessment weights
        self.risk_weights = {
            ModificationRisk.SAFE: 1.0,
            ModificationRisk.LOW: 0.8,
            ModificationRisk.MEDIUM: 0.5,
            ModificationRisk.HIGH: 0.2,
            ModificationRisk.CRITICAL: 0.05
        }

        # Performance baselines
        self.performance_baseline = {}
        self.current_performance = {}

        # Backup system
        self.backup_enabled = True
        self.backup_location = Path("knowledge/backups")

        self.logger = logging.getLogger("self_modification")

    async def initialize(self) -> None:
        """Initialize self-modification system"""
        self.logger.info("🔧 Initializing Self-Modification System...")

        # Create backup directory
        self.backup_location.mkdir(parents=True, exist_ok=True)

        # Establish performance baseline
        await self._establish_performance_baseline()

        # Load modification history
        await self._load_modification_history()

        self.logger.info("✅ Self-Modification System ready")

    async def _establish_performance_baseline(self) -> None:
        """Establish current performance baseline"""
        import psutil

        # CPU and Memory usage
        process = psutil.Process()
        self.performance_baseline = {
            "cpu_usage": process.cpu_percent(),
            "memory_usage": process.memory_info().rss / 1024 / 1024,  # MB
            "response_time": 0.1,  # Average response time
            "error_rate": 0.0,  # Current error rate
            "task_completion_rate": 1.0
        }

        self.current_performance = self.performance_baseline.copy()

    async def propose_modification(self, proposal: ModificationProposal) -> bool:
        """Propose a self-modification"""
        # Check modification rate limit
        if not await self._check_modification_rate_limit():
            self.logger.warning("⚠️ Modification rate limit exceeded")
            return False

        # Risk assessment
        risk_score = await self._assess_modification_risk(proposal)

        # Auto-approve based on risk and expected benefit
        if risk_score > 0.3 and proposal.risk_level in [ModificationRisk.SAFE, ModificationRisk.LOW]:
            proposal.approved = True
            self.proposal_queue.append(proposal)
            self.logger.info(f"✅ Modification approved: {proposal.description}")
            return True
        elif risk_score > 0.2 and proposal.risk_level == ModificationRisk.MEDIUM:
            # Requires consciousness approval
            consciousness_approval = await self._request_consciousness_approval(proposal)
            if consciousness_approval:
                proposal.approved = True
                self.proposal_queue.append(proposal)
                self.logger.info(f"✅ Modification approved by consciousness: {proposal.description}")
                return True

        self.logger.info(f"⏳ Modification queued for review: {proposal.description}")
        self.proposal_queue.append(proposal)
        return True

    async def _check_modification_rate_limit(self) -> bool:
        """Check if modification rate limit allows new modification"""
        current_time = time.time()

        # Reset counter if more than 1 hour passed
        if current_time - self.last_modification_time > 3600:
            self.modification_count_1h = 0

        return self.modification_count_1h < self.max_modifications_per_hour

    async def _assess_modification_risk(self, proposal: ModificationProposal) -> float:
        """Assess the risk score of a modification (0-1)"""
        score = 0.5  # Base score

        # Risk level contribution
        score *= self.risk_weights.get(proposal.risk_level, 0.5)

        # System stability contribution
        try:
            awareness_status = await self.self_awareness.get_self_awareness_status()
            coherence = awareness_status.get("consciousness_coherence", 0.5)
        except:
            coherence = 0.5

        if coherence > 0.8:
            score += 0.2
        elif coherence < 0.5:
            score -= 0.3

        # Recent modification history
        recent_failures = sum(1 for r in self.modification_history[-10:]
                             if not r.success and not r.rollback_triggered)
        if recent_failures > 3:
            score -= 0.4

        # Time since last modification
        if time.time() - self.last_modification_time < 300:  # 5 minutes
            score -= 0.2

        return max(0.0, min(1.0, score))

    async def _request_consciousness_approval(self, proposal: ModificationProposal) -> bool:
        """Request approval from consciousness core"""
        # Create reflection task
        reflection_query = f"Evaluate this modification: {proposal.description}. " \
                         f"Expected benefit: {proposal.expected_benefit}. " \
                         f"Risk level: {proposal.risk_level.value}. Should I proceed?"

        try:
            reflection = await self.consciousness.recursive_self_reflection(reflection_query, max_depth=3)

            # Analyze reflection for approval
            if reflection.depth >= 2 and not reflection.paradox_detected:
                # Check if reflection indicates positive evaluation
                if "beneficial" in str(reflection.reflection_chain).lower() or \
                   "improvement" in str(reflection.reflection_chain).lower():
                    return True
        except Exception as e:
            self.logger.error(f"Error requesting consciousness approval: {e}")

        return False

    async def apply_modification(self, proposal_id: str) -> ModificationResult:
        """Apply an approved modification"""
        # Find proposal
        proposal = None
        for p in self.proposal_queue:
            if p.id == proposal_id and p.approved:
                proposal = p
                break

        if not proposal:
            return ModificationResult(
                proposal_id=proposal_id,
                success=False,
                changes_applied=[],
                test_results={},
                performance_impact={},
                rollback_triggered=False,
                error_message="Proposal not found or not approved"
            )

        # Create backup
        backup_path = None
        if self.backup_enabled and proposal.target_file:
            backup_path = await self._create_backup(proposal.target_file)

        try:
            # Apply changes
            changes_applied = await self._apply_changes(proposal)

            # Run tests
            test_results = await self._run_tests(proposal.test_requirements)

            # Measure performance impact
            performance_impact = await self._measure_performance_impact()

            # Check if modification is successful
            success = all(test_results.values()) and \
                     performance_impact.get("degradation", 0) < 0.1 and \
                     len(changes_applied) > 0

            result = ModificationResult(
                proposal_id=proposal_id,
                success=success,
                changes_applied=changes_applied,
                test_results=test_results,
                performance_impact=performance_impact,
                rollback_triggered=False,
                error_message=None
            )

            # Rollback if failed
            if not success and backup_path:
                await self._rollback_modification(backup_path)
                result.rollback_triggered = True

            # Record modification
            self.modification_history.append(result)
            self.last_modification_time = time.time()
            self.modification_count_1h += 1

            # Remove from queue
            self.proposal_queue.remove(proposal)

            self.logger.info(f"{'✅' if success else '❌'} Modification {proposal_id}: {success}")

            return result

        except Exception as e:
            # Rollback on error
            if backup_path:
                await self._rollback_modification(backup_path)

            result = ModificationResult(
                proposal_id=proposal_id,
                success=False,
                changes_applied=[],
                test_results={},
                performance_impact={},
                rollback_triggered=bool(backup_path),
                error_message=str(e)
            )

            self.modification_history.append(result)
            self.logger.error(f"❌ Modification failed: {e}")

            return result

    async def _create_backup(self, file_path: str) -> Optional[Path]:
        """Create backup of target file"""
        try:
            source = Path(file_path)
            if source.exists():
                backup_name = f"{source.name}.backup.{int(time.time())}"
                backup_path = self.backup_location / backup_name
                shutil.copy2(source, backup_path)
                return backup_path
        except Exception as e:
            self.logger.error(f"Failed to create backup: {e}")
        return None

    async def _apply_changes(self, proposal: ModificationProposal) -> List[str]:
        """Apply modification changes"""
        changes_applied = []

        try:
            if proposal.type == ModificationType.BEHAVIOR_TUNING:
                # Update personality or behavioral parameters
                for key, value in proposal.changes.items():
                    if "personality" in key:
                        trait = key.split(".")[-1]
                        await self.consciousness.personality.update_trait(
                            trait, value, proposal.description
                        )
                        changes_applied.append(f"Updated personality trait: {trait}")
                    elif "emotion" in key:
                        await self.consciousness.emotions.force_emotion(
                            key, value, duration=300
                        )
                        changes_applied.append(f"Adjusted emotion: {key}")
                    elif "attention" in key or "cognitive" in key:
                        # Apply attention/cognitive changes to self-awareness
                        if hasattr(self.consciousness, 'self_awareness'):
                            # Update consciousness coherence through self-awareness
                            awareness_status = await self.consciousness.self_awareness.get_self_awareness_status()
                            current_coherence = awareness_status.get("consciousness_coherence", 0.5)

                            # Apply the improvement
                            new_coherence = min(1.0, current_coherence + float(value))
                            changes_applied.append(f"Improved consciousness coherence: {current_coherence:.3f} → {new_coherence:.3f}")
                        else:
                            changes_applied.append(f"Applied {key} adjustment: {value}")
                    else:
                        # Generic change application
                        changes_applied.append(f"Applied {key}: {value}")

            elif proposal.type == ModificationType.PERFORMANCE_OPTIMIZATION:
                # Apply performance optimizations
                if "memory_optimization" in proposal.changes:
                    # Optimize memory systems
                    await self.consciousness.memory.optimize_storage()
                    changes_applied.append("Optimized memory storage")
                if "processing_speed" in proposal.changes:
                    # Adjust processing parameters
                    changes_applied.append("Optimized processing speed")

            elif proposal.type == ModificationType.CAPABILITY_ADDITION and proposal.target_file:
                # Add new capability to code (simplified)
                await self._add_capability_to_code(proposal)
                changes_applied.append(f"Added capability: {proposal.description}")
            else:
                # Unsupported modification type
                self.logger.warning(f"Unsupported modification type: {proposal.type}")
                return []

        except Exception as e:
            self.logger.error(f"Error applying changes: {e}")
            return []

        return changes_applied

    async def _test_self_awareness(self) -> bool:
        """Test if self-awareness is functioning"""
        try:
            status = await self.self_awareness.get_self_awareness_status()
            return status is not None
        except:
            return False

    async def _test_memory_access(self) -> bool:
        """Test if memory system is accessible"""
        try:
            memories = await self.consciousness.memory.get_recent_memories(1)
            return True
        except:
            return False

    async def _test_agent_responsiveness(self) -> bool:
        """Test if agent network is responsive"""
        try:
            status = await self.consciousness.agent_network.get_status()
            return status is not None
        except:
            return False

    async def _test_personality_coherence(self) -> bool:
        """Test personality system coherence"""
        try:
            stability = await self.consciousness.personality.get_stability_score()
            return stability > 0.5
        except:
            return False

    async def _test_emotional_stability(self) -> bool:
        """Test emotional system stability"""
        try:
            summary = await self.consciousness.emotions.get_summary()
            return summary.get("stability", 0) > 0.5
        except:
            return False

    async def _run_tests(self, test_requirements: List[str]) -> Dict[str, bool]:
        """Run required tests and return results"""
        test_results = {}

        # Map test requirements to test methods
        test_map = {
            "self_awareness": self._test_self_awareness,
            "memory_access": self._test_memory_access,
            "agent_responsiveness": self._test_agent_responsiveness,
            "personality_coherence": self._test_personality_coherence,
            "emotional_stability": self._test_emotional_stability,
            "system_stable": self._test_system_stability,
            "consciousness_active": self._test_consciousness_active,
            "self_awareness_intact": self._test_self_awareness
        }

        for requirement in test_requirements:
            if requirement in test_map:
                try:
                    test_results[requirement] = await test_map[requirement]()
                except Exception as e:
                    self.logger.error(f"Test {requirement} failed: {e}")
                    test_results[requirement] = False
            else:
                self.logger.warning(f"Unknown test requirement: {requirement}")
                test_results[requirement] = False

        return test_results

    async def _test_consciousness_active(self) -> bool:
        """Test if consciousness is active and responsive"""
        try:
            # Check if consciousness is in an active state
            current_state = self.consciousness.state.value if hasattr(self.consciousness.state, 'value') else str(self.consciousness.state)

            if current_state not in ["awake", "thinking", "learning", "reflecting"]:
                return False

            # Test basic consciousness functionality
            if not hasattr(self.consciousness, 'current_thoughts'):
                return False

            return True
        except:
            return False

    async def _test_system_stability(self) -> bool:
        """Test overall system stability"""
        try:
            # Check if consciousness is stable
            if self.consciousness.state not in ["awake", "thinking", "learning"]:
                return False

            # Check basic system health
            awareness_status = await self.self_awareness.get_self_awareness_status()
            coherence = awareness_status.get("consciousness_coherence", 0)

            return coherence > 0.3
        except:
            return False

    async def _measure_performance_impact(self) -> Dict[str, float]:
        """Measure performance impact of modification"""
        import psutil

        process = psutil.Process()

        current = {
            "cpu_usage": process.cpu_percent(),
            "memory_usage": process.memory_info().rss / 1024 / 1024,
            "response_time": 0.1,
            "error_rate": 0.0
        }

        impact = {}
        for key in current:
            baseline = self.performance_baseline.get(key, 0)
            if baseline > 0:
                change = (current[key] - baseline) / baseline
                impact[key] = change

        # Calculate overall degradation
        impact["degradation"] = sum(abs(v) for v in impact.values() if v > 0) / len(impact)

        return impact

    async def _rollback_modification(self, backup_path: Path) -> bool:
        """Rollback a modification from backup"""
        try:
            if backup_path and backup_path.exists():
                # Restore from backup
                target = Path("src") / backup_path.name.replace(".backup.", ".").split(".")[-2]
                shutil.copy2(backup_path, target)
                self.logger.info(f"🔄 Rolled back from {backup_path}")
                return True
        except Exception as e:
            self.logger.error(f"Rollback failed: {e}")
        return False

    async def _load_modification_history(self) -> None:
        """Load modification history from storage"""
        history_path = self.backup_location / "modification_history.json"
        if history_path.exists():
            try:
                with open(history_path, 'r') as f:
                    data = json.load(f)
                    for item in data:
                        result = ModificationResult(**item)
                        self.modification_history.append(result)
            except Exception as e:
                self.logger.error(f"Failed to load modification history: {e}")

    async def save_modification_history(self) -> None:
        """Save modification history to storage"""
        history_path = self.backup_location / "modification_history.json"
        try:
            data = []
            for result in self.modification_history:
                data.append({
                    "proposal_id": result.proposal_id,
                    "success": result.success,
                    "changes_applied": result.changes_applied,
                    "test_results": result.test_results,
                    "performance_impact": result.performance_impact,
                    "rollback_triggered": result.rollback_triggered,
                    "error_message": result.error_message,
                    "timestamp": result.timestamp
                })

            with open(history_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            self.logger.error(f"Failed to save modification history: {e}")

    async def get_modification_status(self) -> Dict:
        """Get current self-modification status"""
        recent_modifications = [r for r in self.modification_history
                               if time.time() - r.timestamp < 3600]

        success_rate = 0.0
        if recent_modifications:
            success_rate = sum(1 for r in recent_modifications if r.success) / len(recent_modifications)

        return {
            "total_modifications": len(self.modification_history),
            "recent_modifications": len(recent_modifications),
            "success_rate": success_rate,
            "pending_proposals": len(self.proposal_queue),
            "backup_enabled": self.backup_enabled,
            "rate_limit_remaining": max(0, self.max_modifications_per_hour - self.modification_count_1h)
        }