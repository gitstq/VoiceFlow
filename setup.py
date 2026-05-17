from setuptools import setup, find_packages

setup(
    name="voiceflow",
    version="0.1.0",
    description="A lightweight Voice AI Agent building engine",
    author="VoiceFlow Team",
    python_requires=">=3.9",
    packages=find_packages(),
    install_requires=[
        "pyyaml>=6.0",
        "rich>=13.0",
        "httpx>=0.25",
        "pydantic>=2.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-asyncio>=0.21",
        ],
    },
    entry_points={
        "console_scripts": [
            "voiceflow=voiceflow.cli:main",
        ],
    },
)
