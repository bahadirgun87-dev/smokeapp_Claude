# Contributing to Smoke Test Automation

Thank you for considering contributing! 🎉

## How to Contribute

### Reporting Bugs
1. Check if the bug already exists in [Issues](https://github.com/bahadirgun87-dev/smokeapp/issues)
2. Create a new issue with:
   - Clear title
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Python version, etc.)
   - Logs/screenshots if applicable

### Suggesting Features
1. Check [existing feature requests](https://github.com/bahadirgun87-dev/smokeapp/issues?q=is%3Aissue+label%3Aenhancement)
2. Create an issue describing:
   - The problem you're solving
   - Your proposed solution
   - Alternative approaches considered
   - Example use cases

### Pull Requests

#### Setup Development Environment
```bash
git clone https://github.com/bahadirgun87-dev/smokeapp.git
cd smokeapp
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

#### Before Submitting PR
- [ ] Code follows existing style
- [ ] Tests pass locally
- [ ] Added tests for new features
- [ ] Updated documentation
- [ ] Commit messages are clear

#### PR Process
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Test thoroughly
5. Commit: `git commit -m "Add amazing feature"`
6. Push: `git push origin feature/amazing-feature`
7. Open PR with detailed description

### Code Style

**Python:**
- Follow PEP 8
- Use type hints
- Document functions with docstrings
- Keep functions small and focused

**Example:**
```python
async def execute_action(
    page: Page,
    scenario: TestScenario,
    timeout: int
) -> None:
    """
    Execute a single test action.
    
    Args:
        page: Playwright page instance
        scenario: Test scenario to execute
        timeout: Timeout in milliseconds
        
    Raises:
        TimeoutError: If action times out
        ValueError: If action type is invalid
    """
    # Implementation...
```

### Testing

Run tests before submitting:
```bash
# API tests
pytest tests/

# Dashboard
streamlit run dashboard/app.py
```

### Documentation

Update docs when changing:
- API endpoints → README.md
- Configuration → README.md, DEPLOYMENT.md
- Examples → EXAMPLES.md
- Deployment → DEPLOYMENT.md

## Project Structure

```
smokeapp/
├── app/                 # FastAPI backend
│   ├── api/            # Route handlers
│   ├── core/           # Config, database
│   ├── models/         # Pydantic schemas
│   └── services/       # Business logic
├── dashboard/          # Streamlit UI
├── tests/              # Test files
└── docs/               # Documentation
```

## Questions?

Open an issue or reach out to maintainers!

Thank you for contributing! 🙏
