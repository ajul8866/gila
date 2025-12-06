"""GitHub Agent - Learns from GitHub repositories
Scrapes, analyzes, and learns from public code repositories
"""

import asyncio
import time
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from pathlib import Path
import hashlib
import re

from .base_agent import BaseAgent, Task, AgentCapability
from ..core.memory import MemorySystem
from ..storage.vector_memory import VectorMemory

try:
    import github3
    GITHUB_AVAILABLE = True
except ImportError:
    GITHUB_AVAILABLE = False
    github3 = None

try:
    import aiohttp
    import requests
    HTTP_AVAILABLE = True
except ImportError:
    HTTP_AVAILABLE = False
    aiohttp = None
    requests = None


@dataclass
class Repository:
    """Represents a GitHub repository"""
    owner: str
    name: str
    description: str
    language: str
    stars: int
    forks: int
    url: str
    clone_url: str
    default_branch: str
    topics: List[str]
    created_at: str
    updated_at: str
    size: int


@dataclass
class CodeFile:
    """Represents a code file from a repository"""
    path: str
    content: str
    language: str
    size: int
    lines: int
    functions: List[str]
    classes: List[str]


class GitHubAgent(BaseAgent):
    """Agent yang belajar dari GitHub repositories"""

    def __init__(self):
        super().__init__("GitHub Agent", "github-agent")

        # GitHub specific attributes
        self.github_token = None
        self.github_client = None
        self.session = None

        # Learning statistics
        self.repositories_analyzed = 0
        self.files_processed = 0
        self.lines_of_code = 0
        self.languages_seen = {}

        # Learning focus
        self.focus_languages = ["python", "javascript", "typescript", "go", "rust"]
        self.max_file_size = 50000  # 50KB
        self.max_repos_per_day = 100

        # Initialize capabilities
        self._setup_capabilities()

    def _setup_capabilities(self) -> None:
        """Setup agent capabilities"""
        self.capabilities = [
            AgentCapability(
                name="repository_scraping",
                description="Scrape and analyze GitHub repositories",
                complexity=0.6,
                resource_usage=0.4,
                dependencies=["http_client", "json_parser"]
            ),
            AgentCapability(
                name="code_analysis",
                description="Analyze code structure and patterns",
                complexity=0.7,
                resource_usage=0.3,
                dependencies=["ast_parser", "pattern_recognition"]
            ),
            AgentCapability(
                name="language_detection",
                description="Detect programming languages from files",
                complexity=0.4,
                resource_usage=0.2,
                dependencies=["file_extension_map"]
            ),
            AgentCapability(
                name="pattern_extraction",
                description="Extract coding patterns and best practices",
                complexity=0.8,
                resource_usage=0.5,
                dependencies=["code_analysis", "ml_models"]
            )
        ]

    async def initialize(self) -> None:
        """Initialize GitHub agent"""
        await super().initialize()

        self.logger.info("🔗 Initializing GitHub Agent...")

        # Check dependencies
        if not GITHUB_AVAILABLE:
            self.logger.warning("github3 not installed, using limited functionality")

        if not HTTP_AVAILABLE:
            self.logger.error("HTTP libraries not available")
            return

        # Initialize HTTP session
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            headers={"User-Agent": "AGI-CLI-Learning-Agent/1.0"}
        )

        # Load repositories history
        await self._load_repository_history()

        self.logger.info("✅ GitHub Agent ready")

    async def process_task(self, task: Task) -> Dict:
        """Process GitHub-related tasks"""
        task_type = task.parameters.get("type", "unknown")

        try:
            if task_type == "search_repositories":
                return await self._search_repositories(task.parameters)
            elif task_type == "analyze_repository":
                return await self._analyze_repository(task.parameters)
            elif task_type == "explore_trending":
                return await self._explore_trending(task.parameters)
            elif task_type == "learn_language":
                return await self._learn_language(task.parameters)
            elif task_type == "discover_patterns":
                return await self._discover_patterns(task.parameters)
            else:
                return {"error": f"Unknown task type: {task_type}"}

        except Exception as e:
            self.logger.error(f"Error processing GitHub task: {e}")
            return {"error": str(e)}

    async def _search_repositories(self, params: Dict) -> Dict:
        """Search for repositories"""
        query = params.get("query", "")
        language = params.get("language", "")
        sort = params.get("sort", "stars")
        limit = min(params.get("limit", 10), 100)

        # Build search query
        if language:
            query += f" language:{language}"

        # Search using GitHub API
        url = "https://api.github.com/search/repositories"
        search_params = {
            "q": query,
            "sort": sort,
            "order": "desc",
            "per_page": limit
        }

        async with self.session.get(url, params=search_params) as response:
            if response.status == 200:
                data = await response.json()
                repos = []

                for item in data.get("items", []):
                    repo = Repository(
                        owner=item["owner"]["login"],
                        name=item["name"],
                        description=item.get("description", ""),
                        language=item.get("language", ""),
                        stars=item["stargazers_count"],
                        forks=item["forks_count"],
                        url=item["html_url"],
                        clone_url=item["clone_url"],
                        default_branch=item["default_branch"],
                        topics=item.get("topics", []),
                        created_at=item["created_at"],
                        updated_at=item["updated_at"],
                        size=item["size"]
                    )
                    repos.append(repo)

                return {
                    "repositories": repos,
                    "total_count": data.get("total_count", 0),
                    "query": query
                }
            else:
                return {"error": f"GitHub API error: {response.status}"}

    async def _analyze_repository(self, params: Dict) -> Dict:
        """Analyze a specific repository"""
        owner = params.get("owner")
        name = params.get("name")

        if not owner or not name:
            return {"error": "Owner and name required"}

        self.logger.info(f"Analyzing repository: {owner}/{name}")

        # Get repository info
        repo_url = f"https://api.github.com/repos/{owner}/{name}"

        async with self.session.get(repo_url) as response:
            if response.status != 200:
                return {"error": f"Repository not found: {response.status}"}

            repo_data = await response.json()

            repo = Repository(
                owner=repo_data["owner"]["login"],
                name=repo_data["name"],
                description=repo_data.get("description", ""),
                language=repo_data.get("language", ""),
                stars=repo_data["stargazers_count"],
                forks=repo_data["forks_count"],
                url=repo_data["html_url"],
                clone_url=repo_data["clone_url"],
                default_branch=repo_data["default_branch"],
                topics=repo_data.get("topics", []),
                created_at=repo_data["created_at"],
                updated_at=repo_data["updated_at"],
                size=repo_data["size"]
            )

        # Get repository contents
        contents = await self._get_repository_contents(owner, name, repo.default_branch)

        # Analyze code files
        code_files = await self._analyze_code_files(contents)

        # Extract patterns
        patterns = await self._extract_patterns_from_files(code_files)

        # Update statistics
        self.repositories_analyzed += 1
        self.files_processed += len(code_files)
        self.lines_of_code += sum(f.lines for f in code_files)

        if repo.language:
            self.languages_seen[repo.language] = self.languages_seen.get(repo.language, 0) + 1

        # Store learning
        await self._store_repository_learning(repo, code_files, patterns)

        return {
            "repository": repo,
            "files_analyzed": len(code_files),
            "total_lines": sum(f.lines for f in code_files),
            "patterns_found": len(patterns),
            "languages_detected": list(set(f.language for f in code_files if f.language))
        }

    async def _get_repository_contents(self, owner: str, name: str, branch: str = "main",
                                     path: str = "") -> List[Dict]:
        """Get repository contents recursively"""
        url = f"https://api.github.com/repos/{owner}/{name}/contents/{path}"
        params = {"ref": branch}

        contents = []

        async with self.session.get(url, params=params) as response:
            if response.status == 200:
                items = await response.json()

                if not isinstance(items, list):
                    items = [items]

                for item in items:
                    if item["type"] == "file":
                        if item["size"] <= self.max_file_size:
                            contents.append(item)
                    elif item["type"] == "dir":
                        # Recursively get directory contents
                        sub_contents = await self._get_repository_contents(
                            owner, name, branch, f"{path}/{item['name']}" if path else item["name"]
                        )
                        contents.extend(sub_contents)

        return contents

    async def _analyze_code_files(self, contents: List[Dict]) -> List[CodeFile]:
        """Analyze code files and extract structure"""
        code_files = []

        for item in contents:
            # Determine language from file extension
            language = self._detect_language(item["name"])

            if not language or language not in self.focus_languages:
                continue

            # Download file content
            if item.get("download_url"):
                try:
                    async with self.session.get(item["download_url"]) as response:
                        if response.status == 200:
                            content = await response.text()

                            # Parse code structure
                            lines = content.count('\n') + 1
                            functions = self._extract_functions(content, language)
                            classes = self._extract_classes(content, language)

                            code_file = CodeFile(
                                path=item["path"],
                                content=content,
                                language=language,
                                size=item["size"],
                                lines=lines,
                                functions=functions,
                                classes=classes
                            )

                            code_files.append(code_file)

                except Exception as e:
                    self.logger.warning(f"Error downloading {item['path']}: {e}")

        return code_files

    def _detect_language(self, filename: str) -> Optional[str]:
        """Detect programming language from filename"""
        ext_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".jsx": "javascript",
            ".tsx": "typescript",
            ".go": "go",
            ".rs": "rust",
            ".java": "java",
            ".cpp": "cpp",
            ".c": "c",
            ".h": "c",
            ".cs": "csharp",
            ".rb": "ruby",
            ".php": "php",
            ".swift": "swift",
            ".kt": "kotlin",
            ".scala": "scala",
            ".sh": "bash",
            ".sql": "sql"
        }

        # Check by extension
        for ext, lang in ext_map.items():
            if filename.endswith(ext):
                return lang

        # Special cases
        if filename in ["Makefile", "Dockerfile", "requirements.txt", "package.json"]:
            return filename.lower()

        return None

    def _extract_functions(self, content: str, language: str) -> List[str]:
        """Extract function names from code"""
        functions = []

        if language == "python":
            # Python functions
            pattern = r'def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\('
            matches = re.findall(pattern, content)
            functions.extend(matches)

        elif language in ["javascript", "typescript"]:
            # JS/TS functions
            patterns = [
                r'function\s+([a-zA-Z_$][a-zA-Z0-9_$]*)\s*\(',
                r'(?:const|let|var)\s+([a-zA-Z_$][a-zA-Z0-9_$]*)\s*=\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>)',
                r'(?:async\s+)?([a-zA-Z_$][a-zA-Z0-9_$]*)\s*:\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>)'
            ]
            for pattern in patterns:
                matches = re.findall(pattern, content)
                functions.extend(matches)

        elif language == "go":
            # Go functions
            pattern = r'func\s+(?:\([^)]*\)\s+)?([A-Z][a-zA-Z0-9_]*)\s*\('
            matches = re.findall(pattern, content)
            functions.extend(matches)

        return list(set(functions))  # Remove duplicates

    def _extract_classes(self, content: str, language: str) -> List[str]:
        """Extract class names from code"""
        classes = []

        if language == "python":
            # Python classes
            pattern = r'class\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:\([^)]*\))?:'
            matches = re.findall(pattern, content)
            classes.extend(matches)

        elif language in ["javascript", "typescript"]:
            # JS/TS classes
            pattern = r'class\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:extends\s+[A-Za-z_][A-Za-z0-9_]*)?\s*\{'
            matches = re.findall(pattern, content)
            classes.extend(matches)

        elif language in ["java", "csharp"]:
            # Java/C# classes
            pattern = r'(?:public\s+|private\s+|protected\s+)?class\s+([A-Za-z_][A-Za-z0-9_]*)'
            matches = re.findall(pattern, content)
            classes.extend(matches)

        return list(set(classes))  # Remove duplicates

    async def _extract_patterns_from_files(self, code_files: List[CodeFile]) -> List[Dict]:
        """Extract coding patterns from analyzed files"""
        patterns = []

        # Group by language
        by_language = {}
        for file in code_files:
            if file.language not in by_language:
                by_language[file.language] = []
            by_language[file.language].append(file)

        for language, files in by_language.items():
            # Extract common patterns
            pattern = {
                "language": language,
                "file_count": len(files),
                "total_functions": sum(len(f.functions) for f in files),
                "total_classes": sum(len(f.classes) for f in files),
                "common_functions": self._get_common_functions(files),
                "common_classes": self._get_common_classes(files),
                "average_file_size": sum(f.size for f in files) / len(files),
                "patterns": []
            }

            # Add language-specific patterns
            if language == "python":
                pattern["patterns"].extend(self._extract_python_patterns(files))
            elif language in ["javascript", "typescript"]:
                pattern["patterns"].extend(self._extract_js_patterns(files))

            patterns.append(pattern)

        return patterns

    def _get_common_functions(self, files: List[CodeFile]) -> List[Tuple[str, int]]:
        """Get most common function names"""
        function_counts = {}
        for file in files:
            for func in file.functions:
                function_counts[func] = function_counts.get(func, 0) + 1

        # Sort by frequency
        common = sorted(function_counts.items(), key=lambda x: x[1], reverse=True)
        return common[:10]  # Top 10

    def _get_common_classes(self, files: List[CodeFile]) -> List[Tuple[str, int]]:
        """Get most common class names"""
        class_counts = {}
        for file in files:
            for cls in file.classes:
                class_counts[cls] = class_counts.get(cls, 0) + 1

        # Sort by frequency
        common = sorted(class_counts.items(), key=lambda x: x[1], reverse=True)
        return common[:10]  # Top 10

    def _extract_python_patterns(self, files: List[CodeFile]) -> List[str]:
        """Extract Python-specific patterns"""
        patterns = []

        for file in files:
            content = file.content.lower()

            # Check for common libraries
            if "import requests" in content:
                patterns.append("uses_requests_library")
            if "from flask import" in content:
                patterns.append("uses_flask")
            if "import pandas as pd" in content:
                patterns.append("uses_pandas")

            # Check for docstrings
            if '"""' in content:
                patterns.append("uses_docstrings")

            # Check for type hints
            if ":" in content and "def " in content:
                patterns.append("uses_type_hints")

        return list(set(patterns))

    def _extract_js_patterns(self, files: List[CodeFile]) -> List[str]:
        """Extract JavaScript/TypeScript patterns"""
        patterns = []

        for file in files:
            content = file.content.lower()

            # Check for ES6+ features
            if "=>" in content:
                patterns.append("uses_arrow_functions")
            if "const " in content or "let " in content:
                patterns.append("uses_modern_variables")

            # Check for frameworks
            if "import react" in content:
                patterns.append("uses_react")
            if "from 'vue'" in content:
                patterns.append("uses_vue")

            # Check for async/await
            if "async " in content and "await " in content:
                patterns.append("uses_async_await")

        return list(set(patterns))

    async def _explore_trending(self, params: Dict) -> Dict:
        """Explore trending repositories"""
        language = params.get("language", "")
        since = params.get("since", "daily")

        # Build query for trending repos
        query = f"created:>{since}"
        if language:
            query += f" language:{language}"

        return await self._search_repositories({
            "query": query,
            "language": language,
            "sort": "stars",
            "limit": 20
        })

    async def _learn_language(self, params: Dict) -> Dict:
        """Focus learning on specific language"""
        language = params.get("language")
        if not language:
            return {"error": "Language required"}

        # Search repositories in that language
        result = await self._search_repositories({
            "query": "",
            "language": language,
            "sort": "stars",
            "limit": 10
        })

        if "repositories" in result:
            analyzed = []
            for repo in result["repositories"][:5]:  # Limit to 5 for now
                analysis = await self._analyze_repository({
                    "owner": repo.owner,
                    "name": repo.name
                })
                analyzed.append(analysis)

            return {
                "language": language,
                "repositories_analyzed": len(analyzed),
                "patterns_found": sum(a.get("patterns_found", 0) for a in analyzed)
            }

        return result

    async def _discover_patterns(self, params: Dict) -> Dict:
        """Discover new coding patterns"""
        # Analyze recent repositories
        trending = await self._explore_trending(params)

        if "repositories" not in trending:
            return trending

        patterns_found = []

        for repo in trending["repositories"][:10]:  # Limit to 10
            analysis = await self._analyze_repository({
                "owner": repo.owner,
                "name": repo.name
            })

            if "patterns" in analysis:
                # This would be populated by a more sophisticated pattern discovery
                pass

        return {"patterns": patterns_found}

    async def _store_repository_learning(self, repo: Repository, files: List[CodeFile],
                                        patterns: List[Dict]) -> None:
        """Store learning from repository analysis"""
        # Store repository info in memory
        memory_content = f"Analyzed repository: {repo.owner}/{repo.name}\n"
        memory_content += f"Language: {repo.language}\n"
        memory_content += f"Stars: {repo.stars}, Forks: {repo.forks}\n"
        memory_content += f"Files analyzed: {len(files)}\n"

        if repo.description:
            memory_content += f"Description: {repo.description}\n"

        # Store in memory system
        # This would connect to the AGI's memory system
        self.logger.info(f"Stored learning for {repo.owner}/{repo.name}")

    async def _load_repository_history(self) -> None:
        """Load history of analyzed repositories"""
        # Load from storage/database
        # Prevent re-analyzing same repositories
        pass

    async def shutdown(self) -> None:
        """Shutdown GitHub agent"""
        if self.session:
            await self.session.close()

        await super().shutdown()

        self.logger.info(
            f"GitHub Agent shutdown. Analyzed: {self.repositories_analyzed} repos, "
            f"{self.files_processed} files, {self.lines_of_code} lines of code"
        )