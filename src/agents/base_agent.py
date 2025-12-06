"""Base Agent Framework - Foundation untuk semua agents AGI CLI
Menyediakan struktur dasar dan komunikasi antar agents
"""

import asyncio
import time
import uuid
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import logging
import json
from queue import Queue


class AgentState(Enum):
    """States yang mungkin untuk agent"""
    IDLE = "idle"
    ACTIVE = "active"
    THINKING = "thinking"
    WORKING = "working"
    WAITING = "waiting"
    ERROR = "error"
    SLEEPING = "sleeping"


class MessageType(Enum):
    """Types pesan untuk komunikasi antar agents"""
    REQUEST = "request"
    RESPONSE = "response"
    BROADCAST = "broadcast"
    STATUS_UPDATE = "status_update"
    EMERGENCY = "emergency"
    DISCOVERY = "discovery"


@dataclass
class Message:
    """Representasi pesan antar agents"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender: str = ""
    receiver: str = ""
    message_type: MessageType = MessageType.REQUEST
    content: Dict = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    priority: float = 0.5  # 0.0 to 1.0
    requires_response: bool = False
    response_to: Optional[str] = None


@dataclass
class AgentCapability:
    """Kemampuan yang dimiliki agent"""
    name: str
    description: str
    complexity: float  # 0.0 to 1.0
    resource_usage: float  # 0.0 to 1.0
    dependencies: List[str] = field(default_factory=list)


@dataclass
class Task:
    """Representasi task untuk agent"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    description: str = ""
    priority: float = 0.5
    parameters: Dict = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    deadline: Optional[float] = None
    assigned_to: Optional[str] = None
    status: str = "pending"


class BaseAgent(ABC):
    """Base class untuk semua agents AGI CLI"""

    def __init__(self, name: str, agent_id: str = None):
        self.name = name
        self.id = agent_id or str(uuid.uuid4())
        self.state = AgentState.IDLE
        self.created_at = time.time()
        self.last_activity = time.time()

        # Core attributes
        self.capabilities: List[AgentCapability] = []
        self.current_tasks: List[Task] = []
        self.completed_tasks: List[Task] = []
        self.message_handlers: Dict[MessageType, Callable] = {}

        # Communication
        self.message_queue = Queue()
        self.send_queue = Queue()
        self.known_agents: Dict[str, Dict] = {}

        # Performance metrics
        self.tasks_completed = 0
        self.tasks_failed = 0
        self.total_processing_time = 0.0
        self.error_count = 0

        # Logging
        self.logger = logging.getLogger(f"agent.{name}")

        # Register default handlers
        self._register_default_handlers()

    @abstractmethod
    async def initialize(self) -> None:
        """Inisialisasi agent - harus diimplementasi oleh subclass"""
        pass

    @abstractmethod
    async def process_task(self, task: Task) -> Dict:
        """Proses task - harus diimplementasi oleh subclass"""
        pass

    async def start(self) -> None:
        """Mulai agent"""
        self.logger.info(f"🤖 Agent {self.name} ({self.id}) starting...")

        try:
            # Initialize
            await self.initialize()

            # Announce presence
            await self._broadcast_presence()

            # Start processing loop
            self.state = AgentState.ACTIVE
            await self._agent_loop()

        except Exception as e:
            self.logger.error(f"❌ Agent {self.name} failed to start: {e}")
            self.state = AgentState.ERROR
            raise

    async def stop(self) -> None:
        """Stop agent gracefully"""
        self.logger.info(f"⏹️ Agent {self.name} stopping...")
        self.state = AgentState.SLEEPING

        # Complete current tasks
        for task in self.current_tasks:
            await self._cancel_task(task)

        # Say goodbye
        await self._broadcast_goodbye()

    async def assign_task(self, task: Task) -> bool:
        """Assign task ke agent"""
        if self.state == AgentState.ERROR:
            return False

        # Check if agent can handle task
        if not await self._can_handle_task(task):
            return False

        task.assigned_to = self.id
        self.current_tasks.append(task)
        self.last_activity = time.time()

        self.logger.info(f"📋 Task assigned: {task.description}")
        return True

    async def send_message(self, message: Message) -> None:
        """Kirim pesan ke agent lain"""
        message.sender = self.id
        self.send_queue.put(message)

    async def receive_message(self, message: Message) -> None:
        """Terima pesan dari agent lain"""
        self.message_queue.put(message)
        self.last_activity = time.time()

    def _register_default_handlers(self) -> None:
        """Register default message handlers"""
        self.message_handlers[MessageType.STATUS_UPDATE] = self._handle_status_update
        self.message_handlers[MessageType.DISCOVERY] = self._handle_discovery
        self.message_handlers[MessageType.EMERGENCY] = self._handle_emergency

    async def _agent_loop(self) -> None:
        """Main processing loop untuk agent"""
        while self.state not in [AgentState.ERROR, AgentState.SLEEPING]:
            try:
                # Process messages
                await self._process_messages()

                # Process tasks
                await self._process_tasks()

                # Update status
                await self._update_status()

                # Sleep a bit
                await asyncio.sleep(0.1)

            except Exception as e:
                self.logger.error(f"Error in agent loop: {e}")
                self.error_count += 1

    async def _process_messages(self) -> None:
        """Process pesan dalam queue"""
        while not self.message_queue.empty():
            try:
                message = self.message_queue.get_nowait()

                # Handle based on type
                handler = self.message_handlers.get(message.message_type)
                if handler:
                    await handler(message)
                else:
                    await self._handle_unknown_message(message)

            except Exception as e:
                self.logger.error(f"Error processing message: {e}")

    async def _process_tasks(self) -> None:
        """Process task yang aktif"""
        if not self.current_tasks:
            self.state = AgentState.IDLE
            return

        self.state = AgentState.WORKING

        # Process tasks by priority
        sorted_tasks = sorted(self.current_tasks, key=lambda t: t.priority, reverse=True)

        for task in sorted_tasks[:3]:  # Max 3 concurrent tasks
            if task.status == "pending":
                try:
                    task.status = "processing"
                    start_time = time.time()

                    # Process the task
                    result = await self.process_task(task)

                    # Record metrics
                    processing_time = time.time() - start_time
                    self.total_processing_time += processing_time

                    # Mark as completed
                    task.status = "completed"
                    self.current_tasks.remove(task)
                    self.completed_tasks.append(task)
                    self.tasks_completed += 1

                    self.logger.info(
                        f"✅ Task completed in {processing_time:.2f}s: {task.description}"
                    )

                    # Send result if requested
                    if task.parameters.get("report_result"):
                        await self._report_task_result(task, result)

                except Exception as e:
                    self.logger.error(f"❌ Task failed: {task.description} - {e}")
                    task.status = "failed"
                    self.tasks_failed += 1

    async def _can_handle_task(self, task: Task) -> bool:
        """Check if agent dapat handle task tertentu"""
        # Simple implementation - override di subclass
        return len(self.current_tasks) < 10  # Max 10 tasks

    async def _broadcast_presence(self) -> None:
        """Broadcast kehadiran agent"""
        message = Message(
            receiver="broadcast",
            message_type=MessageType.DISCOVERY,
            content={
                "action": "announce",
                "agent_name": self.name,
                "agent_id": self.id,
                "capabilities": [
                    {
                        "name": cap.name,
                        "description": cap.description,
                        "complexity": cap.complexity
                    }
                    for cap in self.capabilities
                ]
            }
        )
        await self.send_message(message)

    async def _broadcast_goodbye(self) -> None:
        """Broadcast agent leaving"""
        message = Message(
            receiver="broadcast",
            message_type=MessageType.DISCOVERY,
            content={
                "action": "goodbye",
                "agent_name": self.name,
                "agent_id": self.id
            }
        )
        await self.send_message(message)

    async def _handle_status_update(self, message: Message) -> None:
        """Handle status update message"""
        sender_id = message.sender
        self.known_agents[sender_id] = {
            "name": message.content.get("name", "Unknown"),
            "status": message.content.get("status", "unknown"),
            "last_seen": time.time()
        }

    async def _handle_discovery(self, message: Message) -> None:
        """Handle discovery message"""
        content = message.content
        action = content.get("action")

        if action == "announce":
            # New agent discovered
            self.known_agents[message.sender] = {
                "name": content.get("agent_name", "Unknown"),
                "capabilities": content.get("capabilities", []),
                "discovered_at": time.time()
            }
            self.logger.info(f"👋 Discovered agent: {content.get('agent_name')}")

        elif action == "goodbye":
            # Agent leaving
            if message.sender in self.known_agents:
                name = self.known_agents[message.sender].get("name", "Unknown")
                del self.known_agents[message.sender]
                self.logger.info(f"👋 Agent {name} left")

    async def _handle_emergency(self, message: Message) -> None:
        """Handle emergency message"""
        self.logger.warning(f"🚨 Emergency received from {message.sender}: {message.content}")

    async def _handle_unknown_message(self, message: Message) -> None:
        """Handle unknown message type"""
        self.logger.warning(f"Unknown message type: {message.message_type}")

    async def _update_status(self) -> None:
        """Update dan broadcast status agent"""
        if time.time() - self.last_activity > 300:  # 5 minutes
            # Broadcast status update
            message = Message(
                receiver="broadcast",
                message_type=MessageType.STATUS_UPDATE,
                content={
                    "name": self.name,
                    "status": self.state.value,
                    "tasks_active": len(self.current_tasks),
                    "tasks_completed": self.tasks_completed,
                    "error_count": self.error_count
                }
            )
            await self.send_message(message)

    async def _report_task_result(self, task: Task, result: Dict) -> None:
        """Laporkan hasil task"""
        # Implementation depends on communication system
        pass

    async def _cancel_task(self, task: Task) -> None:
        """Cancel task yang sedang berjalan"""
        task.status = "cancelled"
        if task in self.current_tasks:
            self.current_tasks.remove(task)

    def get_metrics(self) -> Dict:
        """Dapatkan metrik performa agent"""
        return {
            "name": self.name,
            "id": self.id,
            "state": self.state.value,
            "uptime": time.time() - self.created_at,
            "tasks_completed": self.tasks_completed,
            "tasks_failed": self.tasks_failed,
            "tasks_active": len(self.current_tasks),
            "average_processing_time": (
                self.total_processing_time / max(1, self.tasks_completed)
            ),
            "error_count": self.error_count,
            "known_agents": len(self.known_agents),
            "capabilities": len(self.capabilities)
        }


class AgentNetwork:
    """Network untuk mengelola komunikasi antar agents"""

    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.message_router = {}
        self.global_broadcast_queue = Queue()
        self.logger = logging.getLogger("agent_network")

    async def initialize(self) -> None:
        """Inisialisasi network"""
        self.logger.info("🌐 Initializing agent network...")
        # Start message router
        asyncio.create_task(self._message_router_loop())
        self.logger.info("✅ Agent network ready")

    async def register_agent(self, agent: BaseAgent) -> None:
        """Register agent ke network"""
        self.agents[agent.id] = agent
        self.logger.info(f"📝 Registered agent: {agent.name} ({agent.id})")

    async def unregister_agent(self, agent_id: str) -> None:
        """Unregister agent dari network"""
        if agent_id in self.agents:
            name = self.agents[agent_id].name
            del self.agents[agent_id]
            self.logger.info(f"🗑️ Unregistered agent: {name}")

    async def route_message(self, message: Message) -> None:
        """Route pesan ke agent yang tepat"""
        if message.receiver == "broadcast":
            # Broadcast ke semua agents
            self.global_broadcast_queue.put(message)
        else:
            # Direct message
            if message.receiver in self.agents:
                await self.agents[message.receiver].receive_message(message)
            else:
                self.logger.warning(f"Agent {message.receiver} not found")

    async def _message_router_loop(self) -> None:
        """Loop untuk routing pesan"""
        while True:
            try:
                # Process broadcasts
                while not self.global_broadcast_queue.empty():
                    message = self.global_broadcast_queue.get_nowait()
                    for agent_id, agent in self.agents.items():
                        if agent_id != message.sender:
                            await agent.receive_message(message)

                # Process individual agent sends
                for agent in self.agents.values():
                    while not agent.send_queue.empty():
                        message = agent.send_queue.get_nowait()
                        await self.route_message(message)

                await asyncio.sleep(0.1)

            except Exception as e:
                self.logger.error(f"Error in message router: {e}")

    async def get_network_status(self) -> Dict:
        """Dapatkan status network"""
        return {
            "total_agents": len(self.agents),
            "agents": {
                agent_id: agent.get_metrics()
                for agent_id, agent in self.agents.items()
            }
        }

    async def broadcast_task(self, task: Task) -> List[str]:
        """Broadcast task ke semua agents yang capable"""
        capable_agents = []

        for agent_id, agent in self.agents.items():
            if await agent._can_handle_task(task):
                if await agent.assign_task(task):
                    capable_agents.append(agent_id)

        return capable_agents

    async def delegate_task(self, agent_name: str, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Assign a task to a specific agent if it is registered"""
        for agent in self.agents.values():
            if agent.name == agent_name or agent.id == agent_name:
                task = Task(
                    description=task_data.get("description", task_data.get("type", "task")),
                    priority=task_data.get("priority", 0.5),
                    parameters=task_data
                )
                if await agent.assign_task(task):
                    result = await agent.process_task(task)
                    return {
                        "status": "completed",
                        "agent": agent.name,
                        "result": result
                    }
                return {
                    "status": "error",
                    "message": f"Agent {agent.name} not ready for tasks"
                }

        return {
            "status": "error",
            "message": f"Agent {agent_name} not registered"
        }
