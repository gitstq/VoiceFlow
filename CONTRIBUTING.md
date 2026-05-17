# Contributing to VoiceFlow 🎙️

Thank you for your interest in contributing to VoiceFlow! This document provides guidelines for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/VoiceFlow.git`
3. Install in development mode: `pip install -e ".[dev]"`
4. Run tests: `pytest tests/`

## Development Guidelines

### Code Style
- Follow PEP 8
- Use type hints on all functions
- Add docstrings to all public classes and functions
- Keep functions focused and small

### Commit Messages
Follow the Angular commit convention:
- `feat: add new feature`
- `fix: fix a bug`
- `docs: update documentation`
- `refactor: code refactoring`
- `test: add or update tests`
- `chore: maintenance tasks`

### Pull Request Process
1. Create a feature branch from `main`
2. Make your changes with tests
3. Ensure all tests pass: `pytest tests/`
4. Update documentation if needed
5. Submit a PR with a clear description

### Reporting Issues
- Use GitHub Issues
- Include OS, Python version, and reproduction steps
- Attach relevant logs or error messages

## License
By contributing, you agree that your contributions will be licensed under the MIT License.
