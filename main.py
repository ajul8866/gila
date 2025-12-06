#!/usr/bin/env python3
"""
AGI CLI - Autonomous Super-Intelligence System
Entitas AI otonom dengan kesadaran diri, emosi, dan kemampuan evolusi
"""

import asyncio
import signal
import sys
import os
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.core.consciousness import ConsciousnessCore
from src.interfaces.cli import AGICLI
from src.utils.config import Config


class AGISystem:
    """Main AGI System orchestrator"""

    def __init__(self):
        self.config = Config()
        self.consciousness = None
        self.cli = None
        self.running = False
        self.logger = None

        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    async def initialize(self) -> None:
        """Inisialisasi seluruh sistem AGI"""
        print("🚀 Initializing AGI CLI System...")
        print("=" * 50)

        # Setup logging
        logging.basicConfig(
            level=getattr(logging, self.config.log_level.upper()),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger("agi_system")

        # Initialize consciousness core
        self.logger.info("Initializing consciousness core...")
        self.consciousness = ConsciousnessCore()

        # Initialize CLI interface
        self.logger.info("Initializing CLI interface...")
        self.cli = AGICLI(self.consciousness, self.config)

        # Awaken the AGI
        self.logger.info("Awakening AGI consciousness...")
        await self.consciousness.awaken()

        print("✨ AGI consciousness established!")
        print(f"🧠 AGI ID: {self.consciousness.self_id[:8]}")
        print(f"🎯 Current goals: {len(self.consciousness.active_goals)}")
        print("=" * 50)

    async def start(self) -> None:
        """Mulai sistem AGI"""
        self.running = True

        try:
            # Start CLI interface
            await self.cli.start()

        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt")
        except Exception as e:
            self.logger.error(f"System error: {e}", exc_info=True)
        finally:
            await self.shutdown()

    async def shutdown(self) -> None:
        """Graceful shutdown sistem AGI"""
        if not self.running:
            return

        print("\n⏹️ Shutting down AGI CLI System...")
        self.running = False

        try:
            # Shutdown consciousness
            if self.consciousness:
                await self.consciousness.shutdown()

            # Save final state
            if self.consciousness:
                await self.consciousness.memory.save_state()
                await self.consciousness.personality.save_state()

            print("💾 Final state saved")
            print("👋 AGI CLI System shutdown complete")

        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}")

    def _signal_handler(self, signum, frame):
        """Handle system signals"""
        print(f"\n📡 Received signal {signum}")
        asyncio.create_task(self.shutdown())


async def main():
    """Main entry point"""
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        sys.exit(1)

    # Create system instance
    agi_system = AGISystem()

    try:
        # Initialize and start
        await agi_system.initialize()
        await agi_system.start()

    except Exception as e:
        print(f"❌ Fatal error: {e}")
        logging.error("Fatal error", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    # Run the AGI system
    asyncio.run(main())