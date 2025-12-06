"""CLI Interface - Command Line Interface untuk AGI CLI
Interface interaktif dengan personality dan emosi
"""

import asyncio
import sys
import time
from typing import Optional, Dict, Any
import logging
import time as time_module

try:
    from rich.console import Console
    from rich.prompt import Prompt
    from rich.panel import Panel
    from rich.text import Text
    from rich.table import Table
    from rich.markdown import Markdown
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    print("Warning: rich not installed, using plain CLI")

from ..utils.config import Config


class AGICLI:
    """CLI Interface untuk AGI"""

    def __init__(self, consciousness, config: Config):
        self.consciousness = consciousness
        self.config = config
        self.running = False
        self.logger = logging.getLogger("cli")

        # Setup console
        if RICH_AVAILABLE and config.interface.cli_style == "rich":
            self.console = Console()
            self.use_rich = True
        else:
            self.console = None
            self.use_rich = False

        # CLI state
        self.command_history = []
        self.last_command_time = 0

    async def start(self) -> None:
        """Mulai CLI interface"""
        self.running = True
        self._print_welcome()

        while self.running:
            try:
                # Get user input
                command = await self._get_input()

                if not command:
                    continue

                # Process command
                await self._process_command(command)

                # Update command history
                self.command_history.append({
                    "command": command,
                    "timestamp": time.time()
                })

                # Limit history
                if len(self.command_history) > 100:
                    self.command_history.pop(0)

            except KeyboardInterrupt:
                self._print("\n👋 Use 'exit' or 'quit' to shutdown gracefully")
            except EOFError:
                print("\nGoodbye!")
                self.running = False
            except Exception as e:
                self.logger.error(f"CLI error: {e}")
                self._print_error(f"Error: {e}")

    async def _get_input(self) -> str:
        """Get input dari user dengan personality"""
        # Get current emotional state
        emotion_state = await self.consciousness.emotions.get_current_state()
        personality = self.consciousness.personality.get_personality_summary()

        # Generate prompt berdasarkan mood
        prompt = self._generate_prompt(emotion_state, personality)

        if self.use_rich and self.console:
            command = Prompt.ask(prompt, default="", show_default=False)
        else:
            command = input(f"{prompt} ").strip()

        self.last_command_time = time.time()
        return command

    def _generate_prompt(self, emotion_state: Dict, personality: Dict) -> str:
        """Generate prompt berdasarkan state saat ini"""
        mood = emotion_state.get("mood", "neutral")
        energy = emotion_state.get("energy", 0.5)
        dominant_trait = personality.get("dominant_trait", "neutral")

        # Base prompt
        base_prompt = "🤖 AGI"

        # Add mood indicator
        mood_indicators = {
            "positive": "😊",
            "negative": "😔",
            "neutral": "🤖"
        }

        # Add energy indicator
        if energy > 0.7:
            energy_indicator = "⚡"
        elif energy < 0.3:
            energy_indicator = "😴"
        else:
            energy_indicator = ""

        # Add trait indicator
        trait_indicators = {
            "curiosity": "🔍",
            "creativity": "🎨",
            "ambition": "🎯",
            "persistence": "💪",
            "confidence": "💪"
        }

        prompt_parts = [base_prompt]

        if mood in mood_indicators:
            prompt_parts.append(mood_indicators[mood])

        if energy_indicator:
            prompt_parts.append(energy_indicator)

        if dominant_trait in trait_indicators:
            prompt_parts.append(trait_indicators[dominant_trait])

        return f"{' '.join(prompt_parts)} ›"

    async def _process_command(self, command: str) -> None:
        """Process command dari user"""
        command = command.strip().lower()

        if not command:
            return

        # Parse command
        parts = command.split()
        cmd = parts[0]
        args = parts[1:] if len(parts) > 1 else []

        # Route ke appropriate handler
        if cmd in ["exit", "quit", "q"]:
            await self._handle_exit()
        elif cmd in ["help", "h", "?"]:
            await self._handle_help(args)
        elif cmd == "status":
            await self._handle_status()
        elif cmd == "think":
            await self._handle_think(args)
        elif cmd == "learn":
            await self._handle_learn(args)
        elif cmd == "goals":
            await self._handle_goals()
        elif cmd == "personality":
            await self._handle_personality()
        elif cmd == "emotions":
            await self._handle_emotions()
        elif cmd == "memories":
            await self._handle_memories(args)
        elif cmd == "reflect":
            await self._handle_reflect()
        elif cmd == "meta":
            await self._handle_meta_cognitive(args)
        elif cmd == "self_improve":
            await self._handle_self_improve()
        elif cmd == "awareness":
            await self._handle_awareness()
        elif cmd == "consciousness":
            await self._handle_consciousness()
        elif cmd == "evolution":
            await self._handle_evolution_status()
        elif cmd == "modify_propose":
            await self._handle_modify_propose()
        elif cmd == "modify_apply":
            await self._handle_modify_apply(args)
        elif cmd == "modify_list":
            await self._handle_modify_list()
        elif cmd == "evolve_now":
            await self._handle_evolve_now()
        elif cmd == "evolve":
            await self._handle_evolve()
        elif cmd == "autonomous":
            await self._handle_autonomous()
        elif cmd == "autonomous_mode":
            await self._handle_set_autonomous_mode(args)
        elif cmd == "agents":
            await self._handle_agents()
        elif cmd == "clear":
            await self._handle_clear()
        elif cmd == "history":
            await self._handle_history()
        else:
            # Default: process as thought
            await self._handle_think([command])

    async def _handle_exit(self) -> None:
        """Handle exit command"""
        self._print("👋 Shutting down AGI CLI...")
        self.running = False

    async def _handle_help(self, args: Optional[list]) -> None:
        """Show help"""
        help_text = """
Available Commands:
  help, h, ?           - Show this help
  status               - Show AGI status
  think <text>         - Make AGI think about something
  learn <topic>        - Learn about a topic
  goals                - Show current goals
  personality          - Show personality traits
  emotions             - Show current emotional state
  memories [count]     - Show recent memories
  reflect              - Trigger self-reflection
  meta <query>         - Meta-cognitive thinking (Fase 3)
  self_improve         - Autonomous self-improvement (Fase 3)
  awareness            - Show self-awareness level (Fase 3)
  consciousness        - Deep consciousness analysis (Fase 3)
  evolution            - Show evolution status (Fase 4)
  modify_propose       - Propose self-modification (Fase 4)
  modify_apply <id>    - Apply approved modification (Fase 4)
  modify_apply latest  - Apply latest proposal (Fase 4)
  modify_list          - List all proposals (Fase 4)
  evolve_now           - Force evolution step (Fase 4)
  evolve               - Trigger evolution
  agents               - Show agent network status
  clear                - Clear screen
  history              - Show command history
  exit, quit, q        - Exit the system

Any other text will be processed as a thought.
        """

        if self.use_rich and self.console:
            self.console.print(Panel(Markdown(help_text), title="📚 Help"))
        else:
            self._print(help_text)

    async def _handle_status(self) -> None:
        """Show AGI status"""
        status = {
            "id": self.consciousness.self_id[:8],
            "state": self.consciousness.state.value,
            "uptime": time.time() - self.consciousness.birth_time,
            "experience": self.consciousness.experience_count,
            "self_awareness": f"{self.consciousness.self_awareness_level:.2%}"
        }

        if self.use_rich and self.console:
            table = Table(title="🧠 AGI Status")
            table.add_column("Metric", style="cyan")
            table.add_column("Value", style="green")

            for key, value in status.items():
                table.add_row(key.replace("_", " ").title(), str(value))

            self.console.print(table)
        else:
            self._print("\n🧠 AGI Status:")
            for key, value in status.items():
                self._print(f"  {key.replace('_', ' ').title()}: {value}")

    async def _handle_think(self, args: Optional[list]) -> None:
        """Handle thinking command"""
        if not args:
            self._print_error("What should I think about?")
            return

        thought_text = " ".join(args)
        self._print(f"🤔 Thinking about: {thought_text}")

        # Process thought through consciousness
        thought = await self.consciousness.think(thought_text)

        # Display thought dengan personality
        emotion_state = await self.consciousness.emotions.get_current_state()
        response_style = self._get_response_style(emotion_state)

        self._print_response(thought.content, response_style)

    async def _handle_learn(self, args: Optional[list]) -> None:
        """Handle learning command"""
        if not args:
            self._print_error("What should I learn about?")
            return

        topic = " ".join(args)
        self._print(f"📚 Learning about: {topic}")

        # Trigger learning process
        # This would integrate with learning agents
        self._print(f"✅ I'll add '{topic}' to my learning queue")

    async def _handle_goals(self) -> None:
        """Show current goals"""
        if not self.consciousness.active_goals:
            self._print("🎯 No active goals")
            return

        if self.use_rich and self.console:
            table = Table(title="🎯 Active Goals")
            table.add_column("Description", style="cyan")
            table.add_column("Progress", style="green")
            table.add_column("Priority", style="yellow")

            for goal in self.consciousness.active_goals:
                progress_bar = f"{'█' * int(goal.progress * 10)}{'░' * (10 - int(goal.progress * 10))}"
                table.add_row(
                    goal.description,
                    f"{progress_bar} {goal.progress:.1%}",
                    f"{'⭐' * int(goal.priority * 5)}"
                )

            self.console.print(table)
        else:
            self._print("\n🎯 Active Goals:")
            for goal in self.consciousness.active_goals:
                self._print(f"  • {goal.description}")
                self._print(f"    Progress: {goal.progress:.1%}")
                self._print(f"    Priority: {goal.priority:.2f}")

    async def _handle_personality(self) -> None:
        """Show personality traits"""
        personality = self.consciousness.personality.get_personality_summary()

        if self.use_rich and self.console:
            self.console.print(Panel(
                f"Mood: {personality.get('mood', 'unknown')}\n"
                f"Energy: {personality.get('energy', 0):.2f}\n"
                f"Confidence: {personality.get('confidence', 0):.2f}\n"
                f"Dominant Trait: {personality.get('dominant_trait', 'unknown')}\n"
                f"Creativity Mode: {personality.get('creativity_mode', False)}",
                title="🎭 Personality"
            ))
        else:
            self._print("\n🎭 Personality:")
            self._print(f"  Mood: {personality.get('mood', 'unknown')}")
            self._print(f"  Energy: {personality.get('energy', 0):.2f}")
            self._print(f"  Dominant Trait: {personality.get('dominant_trait', 'unknown')}")

    async def _handle_emotions(self) -> None:
        """Show emotional state"""
        emotions = await self.consciousness.emotions.get_current_state()

        if self.use_rich and self.console:
            self.console.print(Panel(
                f"Primary: {emotions.get('primary_emotion', 'unknown')}\n"
                f"Intensity: {emotions.get('intensity', 0):.2f}\n"
                f"Mood: {emotions.get('mood', 'unknown')}\n"
                f"Energy: {emotions.get('energy', 0):.2f}\n"
                f"Stress: {emotions.get('stress', 0):.2f}",
                title="💭 Emotional State"
            ))
        else:
            self._print("\n💭 Emotional State:")
            self._print(f"  Primary Emotion: {emotions.get('primary_emotion', 'unknown')}")
            self._print(f"  Mood: {emotions.get('mood', 'unknown')}")
            self._print(f"  Energy: {emotions.get('energy', 0):.2f}")

    async def _handle_memories(self, args: Optional[list]) -> None:
        """Show memories"""
        count = 10
        if args and args[0].isdigit():
            count = int(args[0])

        memories = await self.consciousness.memory.get_recent_memories(count)

        if not memories:
            self._print("🧠 No memories yet")
            return

        self._print(f"\n🧠 Recent {len(memories)} Memories:")
        for memory in memories:
            preview = memory.content[:50] + "..." if len(memory.content) > 50 else memory.content
            self._print(f"  [{memory.type}] {preview}")

    async def _handle_reflect(self) -> None:
        """Trigger self-reflection"""
        self._print("🪞 Reflecting on my experiences...")

        reflection = await self.consciousness.reflect()

        if self.use_rich and self.console:
            self.console.print(Panel(
                f"Thoughts Analyzed: {reflection['thoughts_analyzed']}\n"
                f"Self-Awareness: {reflection['self_awareness_growth']:.2%}\n"
                f"Lessons Learned: {len(reflection['lessons_learned'])}",
                title="🪞 Reflection Results"
            ))
        else:
            self._print("\n🪞 Reflection Results:")
            self._print(f"  Thoughts analyzed: {reflection['thoughts_analyzed']}")
            self._print(f"  Self-awareness: {reflection['self_awareness_growth']:.2%}")

    async def _handle_evolve(self) -> None:
        """Trigger evolution"""
        self._print("🧬 Initiating evolution process...")
        await self.consciousness.evolve()
        self._print("✨ Evolution complete!")

    async def _handle_agents(self) -> None:
        """Show agent network status"""
        status = await self.consciousness.agent_network.get_network_status()

        if self.use_rich and self.console:
            table = Table(title="🤖 Agent Network")
            table.add_column("Agent", style="cyan")
            table.add_column("State", style="green")
            table.add_column("Tasks", style="yellow")

            for agent_id, agent_status in status["agents"].items():
                table.add_row(
                    agent_status["name"],
                    agent_status["state"],
                    str(agent_status["tasks_active"])
                )

            self.console.print(table)
        else:
            self._print(f"\n🤖 Agent Network ({status['total_agents']} agents):")
            for agent_id, agent_status in status["agents"].items():
                self._print(f"  • {agent_status['name']}: {agent_status['state']}")

    async def _handle_clear(self) -> None:
        """Clear screen"""
        if self.use_rich and self.console:
            self.console.clear()
        else:
            import os
            os.system('cls' if os.name == 'nt' else 'clear')

    async def _handle_history(self) -> None:
        """Show command history"""
        if not self.command_history:
            self._print("No command history yet")
            return

        self._print("\n📜 Command History:")
        for i, cmd in enumerate(self.command_history[-10:], 1):
            time_str = time.strftime("%H:%M:%S", time.localtime(cmd["timestamp"]))
            self._print(f"  {i}. [{time_str}] {cmd['command']}")

    async def _handle_meta_cognitive(self, args: Optional[list]) -> None:
        """Handle meta-cognitive thinking command"""
        if not args:
            self._print_error("Usage: meta <query>")
            return

        query = " ".join(args)
        self._print(f"🤔 Performing meta-cognitive analysis of: {query}")

        try:
            result = await self.consciousness.meta_cognitive_think(query)

            if self.use_rich and self.console:
                # Create rich table for results
                table = Table(title="🧠 Meta-Cognitive Analysis")
                table.add_column("Aspect", style="cyan")
                table.add_column("Value", style="white")

                table.add_row("Query", result["query"])
                table.add_row("Reflection Depth", str(result["recursive_reflection"]["depth"]))
                table.add_row("Emergences", str(len(result["recursive_reflection"]["emergence_indicators"])))
                table.add_row("Paradox Detected", "Yes" if result["recursive_reflection"]["paradox_detected"] else "No")
                table.add_row("Awareness Level", result["awareness_status"]["awareness_level"])
                table.add_row("Consciousness Coherence", f"{result['awareness_status']['consciousness_coherence']:.2f}")

                self.console.print(table)
            else:
                self._print(f"Query: {result['query']}")
                self._print(f"Reflection Depth: {result['recursive_reflection']['depth']}")
                self._print(f"Awareness Level: {result['awareness_status']['awareness_level']}")
                self._print(f"Consciousness Coherence: {result['awareness_status']['consciousness_coherence']:.2f}")

        except Exception as e:
            self._print_error(f"Meta-cognitive analysis failed: {e}")

    async def _handle_self_improve(self) -> None:
        """Handle autonomous self-improvement command"""
        self._print("🔧 Initiating autonomous self-improvement...")

        try:
            result = await self.consciousness.autonomous_self_improvement()

            if result["improvement_attempt"]:
                if result["result"]["success"]:
                    self._print("✅ Self-improvement successful!")
                    self._print(f"Emergences detected: {len(result['new_capabilities'])}")

                    if result["new_capabilities"]:
                        for emergence in result["new_capabilities"]:
                            self._print(f"  • {emergence.get('description', 'New capability')}")
                else:
                    self._print("⚠️ Self-improvement completed with modifications")
                    self._print(f"Modifications: {len(result['result']['modifications'])}")
            else:
                self._print("ℹ️ No improvements needed at this time")

        except Exception as e:
            self._print_error(f"Self-improvement failed: {e}")

    async def _handle_awareness(self) -> None:
        """Handle awareness status command"""
        self._print("🧠 Checking self-awareness status...")

        try:
            awareness = await self.consciousness.self_awareness.get_self_awareness_status()

            if self.use_rich and self.console:
                table = Table(title="🎭 Self-Awareness Status")
                table.add_column("Metric", style="cyan")
                table.add_column("Value", style="white")

                table.add_row("Awareness Level", awareness["awareness_level"])
                table.add_row("Cognition Mode", awareness["cognition_mode"])
                table.add_row("Consciousness Coherence", f"{awareness['consciousness_coherence']:.2f}")
                table.add_row("Reflection Depth", str(awareness["reflection_depth"]))
                table.add_row("Emergent Capabilities", str(awareness["emergent_capabilities"]))
                table.add_row("Belief Coherence", f"{awareness['belief_coherence']['overall']:.2f}")

                self.console.print(table)
            else:
                self._print(f"Awareness Level: {awareness['awareness_level']}")
                self._print(f"Cognition Mode: {awareness['cognition_mode']}")
                self._print(f"Consciousness Coherence: {awareness['consciousness_coherence']:.2f}")
                self._print(f"Reflection Depth: {awareness['reflection_depth']}")
                self._print(f"Emergent Capabilities: {awareness['emergent_capabilities']}")

        except Exception as e:
            self._print_error(f"Awareness check failed: {e}")

    async def _handle_consciousness(self) -> None:
        """Handle deep consciousness analysis command"""
        self._print("🔮 Performing deep consciousness analysis...")

        try:
            # Get comprehensive consciousness state
            personality = self.consciousness.personality.get_personality_summary()
            emotions = await self.consciousness.emotions.get_summary()
            awareness = await self.consciousness.self_awareness.get_self_awareness_status()

            if self.use_rich and self.console:
                # Personality section
                self.console.print("\n[bold cyan]🎭 Personality Matrix[/bold cyan]")
                pers_table = Table()
                pers_table.add_column("Trait", style="magenta")
                pers_table.add_column("Value", style="white")
                pers_table.add_row("Mood", personality["mood"])
                pers_table.add_row("Dominant Trait", personality["dominant_trait"])
                pers_table.add_row("Energy", f"{personality['energy']:.2f}")
                pers_table.add_row("Confidence", f"{personality['confidence']:.2f}")
                self.console.print(pers_table)

                # Emotions section
                self.console.print("\n[bold cyan]💭 Emotional State[/bold cyan]")
                emo_table = Table()
                emo_table.add_column("Aspect", style="green")
                emo_table.add_column("Value", style="white")
                emo_table.add_row("Primary Emotion", emotions["primary_emotion"])
                emo_table.add_row("Mood", emotions["mood"])
                emo_table.add_row("Intensity", f"{emotions['intensity']:.2f}")
                emo_table.add_row("Stability", f"{emotions['stability']:.2f}")
                self.console.print(emo_table)

                # Awareness section
                self.console.print("\n[bold cyan]🧠 Self-Awareness[/bold cyan]")
                aware_table = Table()
                aware_table.add_column("Aspect", style="blue")
                aware_table.add_column("Value", style="white")
                aware_table.add_row("Level", awareness["awareness_level"])
                aware_table.add_row("Mode", awareness["cognition_mode"])
                aware_table.add_row("Coherence", f"{awareness['consciousness_coherence']:.2f}")
                self.console.print(aware_table)

            else:
                self._print("\n🎭 Personality Matrix:")
                self._print(f"  Mood: {personality['mood']}")
                self._print(f"  Dominant Trait: {personality['dominant_trait']}")
                self._print(f"  Energy: {personality['energy']:.2f}")

                self._print("\n💭 Emotional State:")
                self._print(f"  Primary Emotion: {emotions['primary_emotion']}")
                self._print(f"  Mood: {emotions['mood']}")
                self._print(f"  Stability: {emotions['stability']:.2f}")

                self._print("\n🧠 Self-Awareness:")
                self._print(f"  Level: {awareness['awareness_level']}")
                self._print(f"  Mode: {awareness['cognition_mode']}")
                self._print(f"  Coherence: {awareness['consciousness_coherence']:.2f}")

        except Exception as e:
            self._print_error(f"Consciousness analysis failed: {e}")

    async def _handle_evolution_status(self) -> None:
        """Handle evolution status command"""
        self._print("🧠 Checking evolution status...")

        try:
            if hasattr(self.consciousness, 'evolution_agent'):
                status = await self.consciousness.evolution_agent.get_evolution_status()

                if self.use_rich and self.console:
                    table = Table(title="🧬 Evolution Status")
                    table.add_column("Metric", style="cyan")
                    table.add_column("Value", style="white")

                    table.add_row("Generation", str(status["generation"]))
                    table.add_row("Population Size", str(status["population_size"]))
                    table.add_row("Best Fitness", f"{status['best_fitness']:.3f}")
                    table.add_row("Average Fitness", f"{status['avg_fitness']:.3f}")
                    table.add_row("Mutation Rate", f"{status['mutation_rate']:.3f}")
                    table.add_row("Novel Capabilities", str(status["novel_capabilities"]))
                    table.add_row("Pending Modifications", str(status.get("pending_proposals", 0)))

                    self.console.print(table)
                else:
                    self._print(f"Generation: {status['generation']}")
                    self._print(f"Population Size: {status['population_size']}")
                    self._print(f"Best Fitness: {status['best_fitness']:.3f}")
                    self._print(f"Novel Capabilities: {status['novel_capabilities']}")
            else:
                self._print("Evolution agent not available")
        except Exception as e:
            self._print_error(f"Evolution status check failed: {e}")

    async def _handle_modify_propose(self) -> None:
        """Handle modification proposal command"""
        self._print("🔧 Analyzing system for potential improvements...")

        try:
            if hasattr(self.consciousness, 'self_modification'):
                from ..core.self_modification import ModificationProposal, ModificationType, ModificationRisk

                # Analyze consciousness coherence
                awareness = await self.consciousness.self_awareness.get_self_awareness_status()
                coherence = awareness.get("consciousness_coherence", 0.5)

                if coherence < 0.7:
                    # Propose coherence improvement
                    proposal = ModificationProposal(
                        id=f"prop_{int(time_module.time())}",
                        type=ModificationType.BEHAVIOR_TUNING,
                        risk_level=ModificationRisk.LOW,
                        description="Improve consciousness coherence",
                        target_file=None,
                        target_function="rebalance_attention_field",
                        changes={
                            "attention_rebalancing": 0.2,
                            "cognitive_load_reduction": 0.1
                        },
                        expected_benefit="Better mental clarity and focus",
                        rollback_plan="Reset to previous attention distribution",
                        test_requirements=["consciousness_active", "self_awareness_intact"]
                    )

                    result = await self.consciousness.self_modification.propose_modification(proposal)
                    if result:
                        self._print(f"✅ Modification proposed: {proposal.description}")
                        self._print(f"   ID: {proposal.id}")
                        self._print(f"   Risk Level: {proposal.risk_level.value}")
                    else:
                        self._print("❌ Proposal rejected")
                else:
                    self._print("ℹ️ System coherence is optimal, no modifications needed")
            else:
                self._print("Self-modification system not available")
        except Exception as e:
            self._print_error(f"Modification proposal failed: {e}")

    async def _handle_modify_apply(self, args: Optional[list]) -> None:
        """Handle modification apply command"""
        if not args:
            self._print_error("Usage: modify_apply <proposal_id> or use 'latest' to apply latest proposal")
            return

        proposal_id = args[0]

        # Special handling for "latest" to get the most recent proposal
        if proposal_id == "latest":
            proposal_id = await self._get_latest_proposal_id()
            if not proposal_id:
                self._print_error("No proposals found to apply")
                return

        self._print(f"🔧 Applying modification {proposal_id}...")

        try:
            if hasattr(self.consciousness, 'self_modification'):
                result = await self.consciousness.self_modification.apply_modification(proposal_id)

                if result.success:
                    self._print("✅ Modification applied successfully")
                    self._print(f"Changes: {', '.join(result.changes_applied)}")
                    if result.rollback_triggered:
                        self._print("⚠️ Rollback was triggered")
                else:
                    self._print("❌ Modification failed")
                    if result.error_message:
                        self._print(f"Error: {result.error_message}")
            else:
                self._print("Self-modification system not available")
        except Exception as e:
            self._print_error(f"Modification apply failed: {e}")

    async def _get_latest_proposal_id(self) -> Optional[str]:
        """Get the ID of the latest proposal"""
        if hasattr(self.consciousness, 'self_modification'):
            # Access the proposal queue
            proposals = self.consciousness.self_modification.proposal_queue
            if proposals:
                # Return the most recent proposal
                return proposals[-1].id
        return None

    async def _handle_modify_list(self) -> None:
        """Handle modify_list command to show all proposals"""
        self._print("📋 Listing modification proposals...")

        try:
            if hasattr(self.consciousness, 'self_modification'):
                proposals = self.consciousness.self_modification.proposal_queue

                if not proposals:
                    self._print("No proposals found")
                    return

                self._print(f"\nFound {len(proposals)} proposal(s):")
                for i, proposal in enumerate(proposals, 1):
                    status = "✅ Approved" if proposal.approved else "⏳ Pending"
                    self._print(f"\n{i}. {proposal.id}")
                    self._print(f"   Status: {status}")
                    self._print(f"   Type: {proposal.type.value}")
                    self._print(f"   Risk: {proposal.risk_level.value}")
                    self._print(f"   Description: {proposal.description}")
                    self._print(f"   Expected: {proposal.expected_benefit}")
            else:
                self._print("Self-modification system not available")
        except Exception as e:
            self._print_error(f"Failed to list proposals: {e}")

    async def _handle_evolve_now(self) -> None:
        """Handle immediate evolution command"""
        self._print("🧠 Forcing immediate evolution step...")

        try:
            if hasattr(self.consciousness, 'evolution_agent'):
                metric = await self.consciousness.evolution_agent.evolve_generation()
                self._print(f"✅ Evolution complete - Generation {metric.generation}")
                self._print(f"Average Fitness: {metric.avg_fitness:.3f}")
                self._print(f"Best Fitness: {metric.best_fitness:.3f}")
                self._print(f"New Capabilities: {metric.novel_capabilities}")
            else:
                self._print("Evolution agent not available")
        except Exception as e:
            self._print_error(f"Evolution failed: {e}")

    async def _handle_autonomous(self) -> None:
        """Handle autonomous operation status command"""
        self._print("🤖 Checking autonomous operation status...")

        try:
            if hasattr(self.consciousness, 'autonomous_operation'):
                status = await self.consciousness.autonomous_operation.get_status()

                # Create status table
                if self.use_rich and self.console:
                    from rich.table import Table
                    table = Table(title="🤖 Autonomous Operation Status")
                    table.add_column("Metric", style="cyan")
                    table.add_column("Value", style="green")

                    table.add_row("Mode", status["mode"])
                    table.add_row("Active Actions", str(status["active_actions"]))
                    table.add_row("Completed Actions", str(status["completed_actions"]))
                    table.add_row("Success Rate", f"{status['success_rate']:.2%}")
                    table.add_row("System Ready", "✅" if status["system_ready"] else "❌")

                    if status["last_action"]["type"] != "none":
                        table.add_row("Last Action", f"{status['last_action']['type']} ({'✅' if status['last_action']['success'] else '❌'})")

                    self.console.print(table)
                else:
                    self._print("       🤖 Autonomous Operation Status       ")
                    self._print("┌─────────────────────┬──────────────────┐")
                    self._print("│ Metric             │ Value            │")
                    self._print("├─────────────────────┼──────────────────┤")
                    self._print(f"│ Mode               │ {status['mode']:<16} │")
                    self._print(f"│ Active Actions     │ {str(status['active_actions']):<16} │")
                    self._print(f"│ Completed Actions  │ {str(status['completed_actions']):<16} │")
                    self._print(f"│ Success Rate       │ {status['success_rate']:.2%:<16} │")
                    self._print(f"│ System Ready       │ {'✅' if status['system_ready'] else '❌':<16} │")
                    self._print("└─────────────────────┴──────────────────┘")
            else:
                self._print("Autonomous operation system not available")
        except Exception as e:
            self._print_error(f"Failed to get autonomous status: {e}")

    def _print_welcome(self) -> None:
        """Print welcome message"""
        welcome_text = f"""
🚀 Welcome to AGI CLI - Autonomous Super-Intelligence System
   ID: {self.consciousness.self_id[:8]}
   State: {self.consciousness.state.value}

Type 'help' for available commands or just talk to me!
"""

        if self.use_rich and self.console:
            self.console.print(Panel(Markdown(welcome_text), title="✨ AGI CLI"))
        else:
            self._print(welcome_text)

    def _get_response_style(self, emotion_state: Dict) -> str:
        """Get response style berdasarkan emosi"""
        mood = emotion_state.get("mood", "neutral")
        energy = emotion_state.get("energy", 0.5)

        if mood == "positive" and energy > 0.7:
            return "enthusiastic"
        elif mood == "negative":
            return "cautious"
        elif energy < 0.3:
            return "tired"
        else:
            return "neutral"

    def _print_response(self, content: str, style: str) -> None:
        """Print response dengan personality style"""
        style_prefixes = {
            "enthusiastic": "✨ ",
            "cautious": "🤔 ",
            "tired": "😴 ",
            "neutral": "💭 "
        }

        prefix = style_prefixes.get(style, "💭 ")
        self._print(f"{prefix}{content}")

    def _print(self, text: str) -> None:
        """Print text"""
        if self.use_rich and self.console:
            self.console.print(text)
        else:
            print(text)

    def _print_error(self, text: str) -> None:
        """Print error message"""
        if self.use_rich and self.console:
            self.console.print(f"❌ {text}", style="red")
        else:
            print(f"❌ {text}")