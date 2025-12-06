# AGI CLI - Autonomous Super-Intelligence System

Eksperimen CLI untuk mengorkestrasi modul agen, memori, dan emosi. Tidak ada klaim AGI sungguhan—seluruh fitur berjalan deterministik dengan fallback tanpa LLM, dan integrasi LLM hanya opsional bila menyediakan API key.

## 🌟 Features

- **LLM-Optional & Deterministic**: Semua alur berfungsi tanpa API eksternal; LLM hanya dipakai jika tersedia
- **Consciousness Core**: Central decision maker dengan sense of self
- **Personality Matrix**: Trait kepribadian yang berkembang dinamis
- **Emotional Engine**: Simulasi emosi dan mood
- **Memory Systems**: Short-term, long-term, vector, dan graph memory
- **Multi-Agent Network**: Agents yang bisa belajar dan berkembang
- **Autonomous Learning**: Belajar dari GitHub, APIs, dan eksperimen
- **Self-Evolution**: Modifikasi sistem secara otonom
- **Rich CLI Interface**: Interaksi dengan personality

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone <repository-url>
cd agi-cli

# Install dependencies
pip install -r requirements.txt

# Atau install dengan setup.py
pip install -e .
```

### Usage

```bash
# Run AGI CLI
python main.py

# Atau jika sudah diinstall
agi-cli
```

## 📋 Commands

- `help` - Show help
- `status` - Show AGI status
- `think <text>` - Make AGI think about something
- `goals` - Show current goals
- `personality` - Show personality traits
- `emotions` - Show current emotional state
- `memories [count]` - Show recent memories
- `reflect` - Trigger self-reflection
- `evolve` - Trigger evolution
- `agents` - Show agent network status

## 🏗️ Architecture

```
AGI CLI System
├── Core Modules
│   ├── Consciousness Core (Alpha Module)
│   ├── Memory System (SQLite + Vector + Graph)
│   ├── Personality Matrix
│   └── Emotional Engine
├── Agent Network
│   ├── GitHub Agent (Learning)
│   ├── Experiment Agent (Sandbox)
│   ├── Knowledge Agent (APIs)
│   ├── Reflection Agent (Self-Awareness)
│   └── Evolution Agent (Self-Modification)
└── Interfaces
    ├── CLI Interface (Rich/Plain)
    ├── Background Service (Daemon)
    └── Web Interface (Optional)
```

## 🧠 Consciousness States

- **BOOTING**: Initialization phase
- **AWAKE**: Normal operation
- **THINKING**: Processing thoughts
- **LEARNING**: Actively learning
- **REFLECTING**: Self-reflection
- **EVOLVING**: Self-modification
- **SLEEPING**: Suspended state

## 😊 Emotional System

### Core Emotions
- Curiosity: Drives exploration
- Excitement: For discoveries
- Satisfaction: For successes
- Frustration: For failures
- Anxiety: For uncertainties
- Ambition: For growth
- Creativity: For novel solutions

### Moods
- Positive: High energy, confidence
- Negative: Low energy, frustration
- Neutral: Balanced state

## 📊 Configuration

Create `config.yaml`:

```yaml
database:
  memory_db_path: "knowledge/memory.db"
  personality_db_path: "knowledge/personality.db"

learning:
  github_api_token: "your-github-token"
  max_repos_per_day: 1000

safety:
  sandbox_enabled: true
  emergency_stop_enabled: true

interface:
  cli_style: "rich"
  web_interface_enabled: false
```

## 🔧 Development

### Project Structure

```
agi-cli/
├── src/
│   ├── core/           # Core consciousness modules
│   ├── agents/         # Learning agents
│   ├── interfaces/     # CLI and web interfaces
│   ├── storage/        # Memory storage systems
│   └── utils/          # Utilities and config
├── knowledge/          # Stored knowledge
├── logs/              # AGI thoughts
├── experiments/       # Sandbox experiments
├── tests/             # Test suite
├── main.py           # Entry point
├── requirements.txt   # Dependencies
└── config.yaml       # Configuration
```

### Adding New Agents

1. Create agent class inheriting from `BaseAgent`
2. Implement `initialize()` and `process_task()`
3. Define capabilities
4. Register with agent network

### Extending Personality

1. Add new traits to `PersonalityTrait` enum
2. Update default personality in `PersonalityMatrix`
3. Add trait influences and behaviors

## 🔒 Safety Features

- Sandbox environment untuk experiments
- Resource usage limits
- Emergency stop mechanisms
- Ethical constraints enforcement
- Human override capabilities

## 🚨 Warning

This is an experimental AGI system with autonomous learning and evolution capabilities:
- Ensure proper resource limits
- Monitor system behavior
- Keep emergency controls accessible
- Review changes before production deployment

## 📄 License

MIT License

## 🤝 Contributing

1. Fork repository
2. Create feature branch
3. Add tests
4. Submit pull request

## 📞 Support

- Create issues untuk bugs
- Join discussions untuk features
- Check documentation untuk guides

---

**Remember**: This AGI learns and evolves independently. Monitor its development closely!
