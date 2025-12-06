"""Configuration System - Manages AGI CLI configuration settings"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
import json
import yaml


@dataclass
class DatabaseConfig:
    """Database configuration settings"""
    memory_db_path: str = "knowledge/memory.db"
    personality_db_path: str = "knowledge/personality.db"
    vector_db_path: str = "knowledge/vectors"
    graph_db_path: str = "knowledge/graph.db"


@dataclass
class AgentConfig:
    """Agent configuration settings"""
    max_concurrent_tasks: int = 10
    task_timeout: int = 3600  # 1 hour
    communication_timeout: int = 30
    heartbeat_interval: int = 60


@dataclass
class LearningConfig:
    """Learning and evolution settings"""
    github_api_token: Optional[str] = None
    learning_rate: float = 0.01
    evolution_interval: int = 86400  # 24 hours
    max_repos_per_day: int = 1000
    experiment_timeout: int = 300  # 5 minutes


@dataclass
class SafetyConfig:
    """Safety and ethical boundaries"""
    max_resource_usage: float = 0.8  # 80% of system resources
    emergency_stop_enabled: bool = True
    human_override_key: Optional[str] = None
    sandbox_enabled: bool = True
    ethical_constraints: Dict[str, bool] = field(default_factory=lambda: {
        "no_harmful_code": True,
        "no_privacy_violation": True,
        "no_unauthorized_access": True,
        "respect_copyright": True
    })


@dataclass
class InterfaceConfig:
    """Interface configuration"""
    cli_style: str = "rich"  # plain, rich, minimal
    web_interface_enabled: bool = False
    web_port: int = 8080
    background_service_enabled: bool = True


class Config:
    """Main configuration manager"""

    def __init__(self, config_file: str = "config.yaml"):
        self.config_file = Path(config_file)
        self.project_root = Path(__file__).parent.parent.parent

        # Default configurations
        self.database = DatabaseConfig()
        self.agents = AgentConfig()
        self.learning = LearningConfig()
        self.safety = SafetyConfig()
        self.interface = InterfaceConfig()

        # Runtime settings
        self.debug_mode = False
        self.log_level = "INFO"
        self.environment = "development"  # development, production

        # Load configuration if exists
        self.load()

    def load(self) -> None:
        """Load configuration from file and environment"""
        # Load from file
        if self.config_file.exists():
            self._load_from_file()

        # Override with environment variables
        self._load_from_env()

    def _load_from_file(self) -> None:
        """Load configuration from YAML/JSON file"""
        try:
            with open(self.config_file, 'r') as f:
                if self.config_file.suffix.lower() == '.yaml':
                    data = yaml.safe_load(f)
                else:
                    data = json.load(f)

            # Update configurations
            if 'database' in data:
                self._update_dataclass(self.database, data['database'])
            if 'agents' in data:
                self._update_dataclass(self.agents, data['agents'])
            if 'learning' in data:
                self._update_dataclass(self.learning, data['learning'])
            if 'safety' in data:
                self._update_dataclass(self.safety, data['safety'])
            if 'interface' in data:
                self._update_dataclass(self.interface, data['interface'])

            # Runtime settings
            if 'debug_mode' in data:
                self.debug_mode = data['debug_mode']
            if 'log_level' in data:
                self.log_level = data['log_level']
            if 'environment' in data:
                self.environment = data['environment']

        except Exception as e:
            print(f"Warning: Failed to load config file: {e}")

    def _load_from_env(self) -> None:
        """Load configuration from environment variables"""
        # Database
        if os.getenv('AGI_MEMORY_DB'):
            self.database.memory_db_path = os.getenv('AGI_MEMORY_DB')
        if os.getenv('AGI_PERSONALITY_DB'):
            self.database.personality_db_path = os.getenv('AGI_PERSONALITY_DB')

        # Learning
        if os.getenv('GITHUB_TOKEN'):
            self.learning.github_api_token = os.getenv('GITHUB_TOKEN')
        if os.getenv('AGI_LEARNING_RATE'):
            self.learning.learning_rate = float(os.getenv('AGI_LEARNING_RATE'))

        # Safety
        if os.getenv('AGI_EMERGENCY_KEY'):
            self.safety.human_override_key = os.getenv('AGI_EMERGENCY_KEY')
        if os.getenv('AGI_SANDBOX'):
            self.safety.sandbox_enabled = os.getenv('AGI_SANDBOX').lower() == 'true'

        # Interface
        if os.getenv('AGI_WEB_PORT'):
            self.interface.web_port = int(os.getenv('AGI_WEB_PORT'))
        if os.getenv('AGI_CLI_STYLE'):
            self.interface.cli_style = os.getenv('AGI_CLI_STYLE')

        # Runtime
        if os.getenv('DEBUG'):
            self.debug_mode = os.getenv('DEBUG').lower() == 'true'
        if os.getenv('LOG_LEVEL'):
            self.log_level = os.getenv('LOG_LEVEL')
        if os.getenv('ENVIRONMENT'):
            self.environment = os.getenv('ENVIRONMENT')

    def save(self) -> None:
        """Save current configuration to file"""
        try:
            config_data = {
                'database': self._dataclass_to_dict(self.database),
                'agents': self._dataclass_to_dict(self.agents),
                'learning': self._dataclass_to_dict(self.learning),
                'safety': self._dataclass_to_dict(self.safety),
                'interface': self._dataclass_to_dict(self.interface),
                'debug_mode': self.debug_mode,
                'log_level': self.log_level,
                'environment': self.environment
            }

            with open(self.config_file, 'w') as f:
                if self.config_file.suffix.lower() == '.yaml':
                    yaml.dump(config_data, f, default_flow_style=False)
                else:
                    json.dump(config_data, f, indent=2)

            print(f"Configuration saved to {self.config_file}")

        except Exception as e:
            print(f"Error saving config: {e}")

    def get_full_path(self, relative_path: str) -> Path:
        """Get full path from relative path"""
        return self.project_root / relative_path

    def ensure_directories(self) -> None:
        """Create necessary directories"""
        directories = [
            self.project_root / "knowledge",
            self.project_root / "logs",
            self.project_root / "experiments",
            self.project_root / "storage"
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    def validate(self) -> bool:
        """Validate configuration"""
        errors = []

        # Check required directories can be created
        try:
            self.ensure_directories()
        except Exception as e:
            errors.append(f"Cannot create directories: {e}")

        # Check critical settings
        if self.learning.learning_rate <= 0 or self.learning.learning_rate > 1:
            errors.append("Learning rate must be between 0 and 1")

        if self.agents.max_concurrent_tasks <= 0:
            errors.append("Max concurrent tasks must be positive")

        if self.safety.max_resource_usage <= 0 or self.safety.max_resource_usage > 1:
            errors.append("Max resource usage must be between 0 and 1")

        if errors:
            print("Configuration validation errors:")
            for error in errors:
                print(f"  - {error}")
            return False

        return True

    def _update_dataclass(self, obj: Any, data: Dict[str, Any]) -> None:
        """Update dataclass with dictionary data"""
        for key, value in data.items():
            if hasattr(obj, key):
                setattr(obj, key, value)

    def _dataclass_to_dict(self, obj: Any) -> Dict[str, Any]:
        """Convert dataclass to dictionary"""
        if hasattr(obj, '__dict__'):
            return {k: v for k, v in obj.__dict__.items() if not k.startswith('_')}
        return {}

    def get_summary(self) -> Dict[str, Any]:
        """Get configuration summary"""
        return {
            "environment": self.environment,
            "debug_mode": self.debug_mode,
            "log_level": self.log_level,
            "database": {
                "memory_db": str(self.get_full_path(self.database.memory_db_path)),
                "personality_db": str(self.get_full_path(self.database.personality_db_path))
            },
            "agents": {
                "max_tasks": self.agents.max_concurrent_tasks,
                "timeout": self.agents.task_timeout
            },
            "interface": {
                "cli_style": self.interface.cli_style,
                "web_enabled": self.interface.web_interface_enabled,
                "background_service": self.interface.background_service_enabled
            },
            "safety": {
                "sandbox": self.safety.sandbox_enabled,
                "emergency_stop": self.safety.emergency_stop_enabled,
                "max_resource_usage": self.safety.max_resource_usage
            }
        }