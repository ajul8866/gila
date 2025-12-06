"""Setup script untuk AGI CLI"""

from setuptools import setup, find_packages

setup(
    name="agi-cli",
    version="0.1.0",
    description="Autonomous Super-Intelligence CLI System",
    packages=find_packages(),
    py_modules=["main"],
    install_requires=[
        # Core requirements dari requirements.txt
        "fastapi>=0.104.1",
        "uvicorn>=0.24.0",
        "click>=8.1.7",
        "pydantic>=2.5.0",
        "pydantic-settings>=2.1.0",
        "typer>=0.9.0",
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.0",
        "scrapy>=2.11.0",
        "github3.py>=4.0.1",
        "aiohttp>=3.9.0",
        "httpx>=0.25.0",
        "celery>=5.3.4",
        "websockets>=12.0",
        "aioredis>=2.0.0",
        "python-dotenv>=1.0.0",
        "rich>=13.7.0",
        "tqdm>=4.66.0",
        "python-dateutil>=2.8.0",
        "pyyaml>=6.0",
        "jinja2>=3.1.0",
        "numpy>=1.24.0",
        "psutil>=5.9.0",
        "structlog>=23.2.0",
        "colorlog>=6.8.0",
        "cryptography>=41.0.0",
        "passlib>=1.7.0",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "agi-cli=main:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)