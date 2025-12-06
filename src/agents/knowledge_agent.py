"""Knowledge Agent - Gathers knowledge from various sources
Integrates APIs, documentation, and online resources
"""

import asyncio
import time
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from pathlib import Path
import hashlib
import re
import xml.etree.ElementTree as ET

from .base_agent import BaseAgent, Task, AgentCapability

try:
    import aiohttp
    from bs4 import BeautifulSoup
    HTTP_AVAILABLE = True
except ImportError:
    HTTP_AVAILABLE = False
    aiohttp = None
    BeautifulSoup = None

try:
    import feedparser
    RSS_AVAILABLE = True
except ImportError:
    RSS_AVAILABLE = False
    feedparser = None


@dataclass
class KnowledgeSource:
    """Represents a knowledge source"""
    name: str
    url: str
    type: str  # api, documentation, rss, news, research
    last_updated: float = field(default_factory=time.time)
    update_frequency: int = 3600  # seconds
    credentials: Dict = field(default_factory=dict)
    enabled: bool = True


@dataclass
class KnowledgeItem:
    """A piece of knowledge"""
    id: str
    source: str
    title: str
    content: str
    url: Optional[str] = None
    author: Optional[str] = None
    published_date: Optional[float] = None
    tags: List[str] = field(default_factory=list)
    relevance: float = 0.5
    verified: bool = False


class KnowledgeAgent(BaseAgent):
    """Agent untuk mengumpulkan dan mengelola knowledge dari berbagai sumber"""

    def __init__(self):
        super().__init__("Knowledge Agent", "knowledge-agent")

        # Knowledge sources
        self.sources: Dict[str, KnowledgeSource] = {}
        self.knowledge_items: List[KnowledgeItem] = []
        self.max_items = 10000

        # HTTP session
        self.session = None

        # Learning focus areas
        self.focus_topics = [
            "artificial intelligence",
            "machine learning",
            "software engineering",
            "algorithms",
            "data structures",
            "programming languages",
            "development tools"
        ]

        # API configurations
        self.api_configs = {
            "stackoverflow": {
                "base_url": "https://api.stackexchange.com/2.3",
                "rate_limit": 100  # requests per day
            },
            "github": {
                "base_url": "https://api.github.com",
                "rate_limit": 5000  # requests per hour
            },
            "arxiv": {
                "base_url": "http://export.arxiv.org/api/query",
                "rate_limit": None  # No strict limit
            }
        }

        # Initialize capabilities
        self._setup_capabilities()

    def _setup_capabilities(self) -> None:
        """Setup agent capabilities"""
        self.capabilities = [
            AgentCapability(
                name="api_integration",
                description="Integrate with various APIs for knowledge",
                complexity=0.7,
                resource_usage=0.4,
                dependencies=["http_client", "json_parser"]
            ),
            AgentCapability(
                name="documentation_parsing",
                description="Parse and extract knowledge from documentation",
                complexity=0.6,
                resource_usage=0.3,
                dependencies=["html_parser", "text_processing"]
            ),
            AgentCapability(
                name="rss_feeds",
                description="Consume RSS feeds for latest information",
                complexity=0.5,
                resource_usage=0.2,
                dependencies=["rss_parser", "xml_parser"]
            ),
            AgentCapability(
                name="knowledge_synthesis",
                description="Synthesize knowledge from multiple sources",
                complexity=0.8,
                resource_usage=0.5,
                dependencies=["nlp", "graph_database"]
            )
        ]

    async def initialize(self) -> None:
        """Initialize knowledge agent"""
        await super().initialize()

        self.logger.info("📚 Initializing Knowledge Agent...")

        # Check dependencies
        if not HTTP_AVAILABLE:
            self.logger.error("HTTP libraries not available")
            return

        # Initialize HTTP session
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            headers={"User-Agent": "AGI-CLI-Knowledge-Agent/1.0"}
        )

        # Setup default sources
        await self._setup_default_sources()

        # Load existing knowledge
        await self._load_knowledge()

        self.logger.info("✅ Knowledge Agent ready")

    async def _setup_default_sources(self) -> None:
        """Setup default knowledge sources"""
        # StackOverflow
        self.sources["stackoverflow"] = KnowledgeSource(
            name="StackOverflow",
            url="https://api.stackexchange.com/2.3",
            type="api",
            update_frequency=1800  # 30 minutes
        )

        # GitHub trending
        self.sources["github_trending"] = KnowledgeSource(
            name="GitHub Trending",
            url="https://api.github.com",
            type="api",
            update_frequency=3600  # 1 hour
        )

        # ArXiv (research papers)
        self.sources["arxiv"] = KnowledgeSource(
            name="ArXiv",
            url="http://export.arxiv.org/api/query",
            type="api",
            update_frequency=86400  # Daily
        )

        # Hacker News
        self.sources["hackernews"] = KnowledgeSource(
            name="Hacker News",
            url="https://hnrss.org/frontpage",
            type="rss",
            update_frequency=1800  # 30 minutes
        )

    async def process_task(self, task: Task) -> Dict:
        """Process knowledge-related tasks"""
        task_type = task.parameters.get("type", "unknown")

        try:
            if task_type == "search_knowledge":
                return await self._search_knowledge(task.parameters)
            elif task_type == "fetch_stackoverflow":
                return await self._fetch_stackoverflow(task.parameters)
            elif task_type == "fetch_github":
                return await self._fetch_github(task.parameters)
            elif task_type == "fetch_arxiv":
                return await self._fetch_arxiv(task.parameters)
            elif task_type == "fetch_rss":
                return await self._fetch_rss(task.parameters)
            elif task_type == "process_documentation":
                return await self._process_documentation(task.parameters)
            elif task_type == "update_sources":
                return await self._update_all_sources()
            elif task_type == "synthesize_knowledge":
                return await self._synthesize_knowledge(task.parameters)
            else:
                return {"error": f"Unknown task type: {task_type}"}

        except Exception as e:
            self.logger.error(f"Error processing knowledge task: {e}")
            return {"error": str(e)}

    async def _search_knowledge(self, params: Dict) -> Dict:
        """Search existing knowledge base"""
        query = params.get("query", "")
        limit = min(params.get("limit", 10), 100)

        if not query:
            return {"error": "Query required"}

        # Simple text search
        results = []
        query_lower = query.lower()

        for item in self.knowledge_items:
            if (query_lower in item.title.lower() or
                query_lower in item.content.lower()):
                results.append({
                    "id": item.id,
                    "title": item.title,
                    "content": item.content[:200] + "..." if len(item.content) > 200 else item.content,
                    "source": item.source,
                    "url": item.url,
                    "relevance": item.relevance
                })

        # Sort by relevance and limit
        results.sort(key=lambda x: x["relevance"], reverse=True)
        return {
            "query": query,
            "results": results[:limit],
            "total": len(results)
        }

    async def _fetch_stackoverflow(self, params: Dict) -> Dict:
        """Fetch knowledge from StackOverflow API"""
        query = params.get("query", "")
        tags = params.get("tags", [])
        limit = min(params.get("limit", 10), 100)

        if not query and not tags:
            return {"error": "Query or tags required"}

        # Build API request
        api_url = self.api_configs["stackoverflow"]["base_url"]
        endpoint = "/search/advanced"

        search_params = {
            "order": "desc",
            "sort": "relevance",
            "site": "stackoverflow",
            "pagesize": limit
        }

        if query:
            search_params["q"] = query

        if tags:
            search_params["tagged"] = ";".join(tags)

        try:
            async with self.session.get(f"{api_url}{endpoint}", params=search_params) as response:
                if response.status == 200:
                    data = await response.json()
                    items = data.get("items", [])

                    knowledge_items = []
                    for item in items:
                        knowledge = KnowledgeItem(
                            id=f"so_{item['question_id']}",
                            source="stackoverflow",
                            title=item.get("title", ""),
                            content=self._strip_html(item.get("body", "")),
                            url=item.get("link"),
                            author=item.get("owner", {}).get("display_name"),
                            published_date=item.get("creation_date"),
                            tags=item.get("tags", []),
                            relevance=item.get("score", 0) / 100.0  # Normalize
                        )

                        knowledge_items.append(knowledge)
                        self.knowledge_items.append(knowledge)

                    # Trim knowledge items if needed
                    if len(self.knowledge_items) > self.max_items:
                        self.knowledge_items = self.knowledge_items[-self.max_items:]

                    return {
                        "source": "stackoverflow",
                        "items_fetched": len(knowledge_items),
                        "query": query,
                        "tags": tags
                    }
                else:
                    return {"error": f"StackOverflow API error: {response.status}"}

        except Exception as e:
            self.logger.error(f"Error fetching from StackOverflow: {e}")
            return {"error": str(e)}

    async def _fetch_github(self, params: Dict) -> Dict:
        """Fetch knowledge from GitHub API"""
        query = params.get("query", "")
        sort = params.get("sort", "stars")
        limit = min(params.get("limit", 10), 100)

        # Search GitHub repositories
        api_url = self.api_configs["github"]["base_url"]
        endpoint = "/search/repositories"

        search_params = {
            "q": query,
            "sort": sort,
            "order": "desc",
            "per_page": limit
        }

        try:
            async with self.session.get(f"{api_url}{endpoint}", params=search_params) as response:
                if response.status == 200:
                    data = await response.json()
                    items = data.get("items", [])

                    knowledge_items = []
                    for item in items:
                        # Create README URL
                        readme_url = f"{api_url}/repos/{item['full_name']}/readme"

                        async with self.session.get(readme_url) as readme_response:
                            readme_content = ""
                            if readme_response.status == 200:
                                readme_data = await readme_response.json()
                                if readme_data.get("content"):
                                    import base64
                                    readme_content = base64.b64decode(readme_data["content"]).decode()

                            knowledge = KnowledgeItem(
                                id=f"github_{item['id']}",
                                source="github",
                                title=item.get("full_name", ""),
                                content=readme_content[:1000],  # Limit content
                                url=item.get("html_url"),
                                author=item.get("owner", {}).get("login"),
                                published_date=item.get("created_at"),
                                tags=item.get("topics", []),
                                relevance=item.get("stargazers_count", 0) / 1000.0
                            )

                            knowledge_items.append(knowledge)
                            self.knowledge_items.append(knowledge)

                    return {
                        "source": "github",
                        "repositories_fetched": len(knowledge_items),
                        "query": query
                    }
                else:
                    return {"error": f"GitHub API error: {response.status}"}

        except Exception as e:
            self.logger.error(f"Error fetching from GitHub: {e}")
            return {"error": str(e)}

    async def _fetch_arxiv(self, params: Dict) -> Dict:
        """Fetch research papers from ArXiv"""
        query = params.get("query", "")
        limit = min(params.get("limit", 10), 100)

        # Build ArXiv query
        if not query:
            # Default to AI/ML papers
            query = "cat:cs.AI OR cat:cs.LG"

        arxiv_url = f"http://export.arxiv.org/api/query?search_query={query}&start=0&max_results={limit}"

        try:
            async with self.session.get(arxiv_url) as response:
                if response.status == 200:
                    xml_content = await response.text()
                    root = ET.fromstring(xml_content)

                    # Parse Atom feed
                    namespace = {"atom": "http://www.w3.org/2005/Atom"}
                    entries = root.findall("atom:entry", namespace)

                    knowledge_items = []
                    for entry in entries[:limit]:
                        title_elem = entry.find("atom:title", namespace)
                        summary_elem = entry.find("atom:summary", namespace)
                        link_elem = entry.find("atom:id", namespace)
                        published_elem = entry.find("atom:published", namespace)

                        title = title_elem.text if title_elem is not None else ""
                        summary = summary_elem.text if summary_elem is not None else ""
                        link = link_elem.text if link_elem is not None else ""
                        published = published_elem.text if published_elem is not None else ""

                        # Parse date
                        published_date = None
                        if published:
                            try:
                                from datetime import datetime
                                published_date = datetime.fromisoformat(published.replace("Z", "+00:00")).timestamp()
                            except:
                                pass

                        knowledge = KnowledgeItem(
                            id=f"arxiv_{hashlib.sha256(title.encode()).hexdigest()[:16]}",
                            source="arxiv",
                            title=title,
                            content=summary[:1000],  # Limit content
                            url=link,
                            published_date=published_date,
                            tags=["research", "paper"],
                            relevance=0.5
                        )

                        knowledge_items.append(knowledge)
                        self.knowledge_items.append(knowledge)

                    return {
                        "source": "arxiv",
                        "papers_fetched": len(knowledge_items),
                        "query": query
                    }
                else:
                    return {"error": f"ArXiv API error: {response.status}"}

        except Exception as e:
            self.logger.error(f"Error fetching from ArXiv: {e}")
            return {"error": str(e)}

    async def _fetch_rss(self, params: Dict) -> Dict:
        """Fetch knowledge from RSS feeds"""
        source_name = params.get("source", "hackernews")
        limit = min(params.get("limit", 20), 100)

        if source_name not in self.sources:
            return {"error": f"Unknown RSS source: {source_name}"}

        source = self.sources[source_name]

        if not RSS_AVAILABLE:
            return {"error": "RSS parser not available"}

        try:
            # Parse RSS feed
            feed = feedparser.parse(source.url)
            entries = feed.entries[:limit]

            knowledge_items = []
            for entry in entries:
                title = entry.get("title", "")
                content = entry.get("description", entry.get("summary", ""))
                link = entry.get("link", "")
                author = entry.get("author", "")

                knowledge = KnowledgeItem(
                    id=f"rss_{source_name}_{hashlib.sha256(title.encode()).hexdigest()[:16]}",
                    source=source_name,
                    title=title,
                    content=self._strip_html(content)[:1000],
                    url=link,
                    author=author,
                    tags=["news", source_name],
                    relevance=0.5
                )

                knowledge_items.append(knowledge)
                self.knowledge_items.append(knowledge)

            return {
                "source": source_name,
                "items_fetched": len(knowledge_items)
            }

        except Exception as e:
            self.logger.error(f"Error fetching RSS from {source_name}: {e}")
            return {"error": str(e)}

    async def _process_documentation(self, params: Dict) -> Dict:
        """Process and extract knowledge from documentation"""
        url = params.get("url", "")
        if not url:
            return {"error": "URL required"}

        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    html = await response.text()

                    # Parse HTML
                    if BeautifulSoup:
                        soup = BeautifulSoup(html, 'html.parser')

                        # Remove scripts and styles
                        for script in soup(["script", "style"]):
                            script.decompose()

                        # Extract text
                        text = soup.get_text()

                        # Clean up text
                        lines = (line.strip() for line in text.splitlines())
                        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                        content = ' '.join(chunk for chunk in chunks if chunk)

                        # Create knowledge item
                        knowledge = KnowledgeItem(
                            id=f"doc_{hashlib.sha256(url.encode()).hexdigest()[:16]}",
                            source="documentation",
                            title=soup.title.string if soup.title else url,
                            content=content[:2000],  # Limit content
                            url=url,
                            tags=["documentation"],
                            relevance=0.5
                        )

                        self.knowledge_items.append(knowledge)

                        return {
                            "source": "documentation",
                            "url": url,
                            "title": knowledge.title,
                            "content_length": len(content)
                        }
                    else:
                        return {"error": "BeautifulSoup not available for HTML parsing"}

                else:
                    return {"error": f"HTTP error: {response.status}"}

        except Exception as e:
            self.logger.error(f"Error processing documentation: {e}")
            return {"error": str(e)}

    async def _update_all_sources(self) -> Dict:
        """Update all enabled knowledge sources"""
        updated = []
        failed = []

        for source_id, source in self.sources.items():
            if not source.enabled:
                continue

            # Check if update is needed
            if time.time() - source.last_updated < source.update_frequency:
                continue

            try:
                if source.type == "api":
                    if source.name == "StackOverflow":
                        result = await self._fetch_stackoverflow({"query": "python", "limit": 5})
                    elif source.name == "GitHub Trending":
                        result = await self._fetch_github({"query": "stars:>1000", "limit": 5})
                    elif source.name == "ArXiv":
                        result = await self._fetch_arxiv({"query": "machine learning", "limit": 5})

                elif source.type == "rss":
                    result = await self._fetch_rss({"source": source_id})

                source.last_updated = time.time()
                updated.append(source_id)

            except Exception as e:
                self.logger.error(f"Failed to update {source_id}: {e}")
                failed.append({"source": source_id, "error": str(e)})

        return {
            "updated": updated,
            "failed": failed,
            "total_sources": len(self.sources)
        }

    async def _synthesize_knowledge(self, params: Dict) -> Dict:
        """Synthesize knowledge from multiple sources"""
        topic = params.get("topic", "")
        limit = min(params.get("limit", 10), 100)

        if not topic:
            return {"error": "Topic required"}

        # Search for knowledge on topic
        search_result = await self._search_knowledge({
            "query": topic,
            "limit": limit
        })

        if "results" not in search_result:
            return search_result

        results = search_result["results"]

        # Synthesize information
        synthesis = {
            "topic": topic,
            "sources_found": len(set(r["source"] for r in results)),
            "key_points": self._extract_key_points(results),
            "summary": self._generate_summary(results, topic)
        }

        return synthesis

    def _extract_key_points(self, results: List[Dict]) -> List[str]:
        """Extract key points from results"""
        # Simple extraction - in production, use NLP
        key_points = []

        # Find common themes
        all_text = " ".join(r["content"] for r in results)

        # Look for patterns (simplified)
        patterns = [
            r"important to",
            r"key is",
            r"main point",
            r"remember that",
            r"note that"
        ]

        for pattern in patterns:
            matches = re.findall(pattern + r" ([^.]*).", all_text, re.IGNORECASE)
            for match in matches[:3]:  # Limit matches
                key_points.append(f"{pattern.capitalize()} {match}")

        return key_points[:10]  # Limit to 10 points

    def _generate_summary(self, results: List[Dict], topic: str) -> str:
        """Generate summary of results"""
        if not results:
            return f"No information found about {topic}"

        # Simple summary - in production, use advanced NLP
        total_results = len(results)
        sources = list(set(r["source"] for r in results))

        summary = f"Found {total_results} results about {topic} from {len(sources)} sources: "
        summary += ", ".join(sources)

        # Add top result
        if results:
            top_result = results[0]
            summary += f"\n\nTop result: {top_result['title']}"

        return summary

    def _strip_html(self, text: str) -> str:
        """Strip HTML tags from text"""
        if BeautifulSoup:
            soup = BeautifulSoup(text, 'html.parser')
            return soup.get_text()
        else:
            # Simple regex fallback
            return re.sub(r'<[^>]+>', '', text)

    async def _load_knowledge(self) -> None:
        """Load existing knowledge from storage"""
        # Load from database or file
        # For now, start with empty knowledge base
        pass

    async def shutdown(self) -> None:
        """Shutdown knowledge agent"""
        if self.session:
            await self.session.close()

        await super().shutdown()

        self.logger.info(f"Knowledge Agent shutdown. Collected {len(self.knowledge_items)} knowledge items")