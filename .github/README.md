# GitHub Workflows Configuration

## Available Workflows

### 1. Tests Workflow (.github/workflows/tests.yml)
Runs on every push and pull request to validate:
- Python syntax
- Module imports
- API endpoints
- Detection pipeline
- Integration tests

### 2. Code Quality Workflow (.github/workflows/code-quality.yml)
Checks:
- Code formatting (black)
- Linting (pylint)
- Type hints (mypy)

## How to Enable

All workflows are configured in `.github/workflows/`. They will run automatically when you:
1. Push to the repository
2. Create a pull request
3. Manually trigger via Actions tab

See individual workflow files for specific triggers and actions.
