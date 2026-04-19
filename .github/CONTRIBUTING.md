# Contributing to ADFRTOD

Thank you for your interest in contributing to the Vision-Based Autonomous Road Irregularity Detection Using UAV project!

## How to Contribute

### 1. Report Bugs
If you find a bug, please open an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs. actual behavior
- Environment details (OS, Python version, GPU info)

### 2. Suggest Features
Feature suggestions should include:
- Clear problem statement
- Proposed solution
- Use cases

### 3. Submit Pull Requests

#### Before Starting
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Follow code style guidelines

#### Code Standards
- Follow PEP 8 for Python code
- Add docstrings to all functions
- Write unit tests for new features
- Maintain type hints

#### Making Changes
1. Keep commits atomic and well-documented
2. Test your changes thoroughly
3. Update documentation if needed

#### Pull Request Process
1. Push to your fork
2. Create a pull request with clear description
3. Link any related issues
4. Wait for review and respond to feedback

### 4. Improve Documentation
- Fix typos and clarity issues
- Add examples or tutorials
- Update outdated sections

## Development Setup

```bash
# Clone your fork
git clone https://github.com/yourusername/ADFRTOD.git
cd ADFRTOD

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt
pip install pytest pytest-cov

# Run tests
pytest tests/
```

## Testing

Before submitting a PR, ensure all tests pass:

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src

# Run specific test
pytest tests/test_detection.py
```

## Code Style

- **Python**: PEP 8 (use `black` for formatting)
- **Docstrings**: Google style
- **Type hints**: Use for function signatures

Example:
```python
def detect_road_irregularities(image: np.ndarray, confidence: float = 0.5) -> Dict[str, Any]:
    """Detect road irregularities in an image.
    
    Args:
        image: Input image as numpy array
        confidence: Confidence threshold (0-1)
        
    Returns:
        Dictionary containing detections and metadata
    """
    pass
```

## Commit Messages

Use clear, descriptive commit messages:

```
✨ feat: Add SAHI integration for improved overlap detection
🐛 fix: Correct CLAHE enhancement parameters
📝 docs: Update training guide with Colab link
🧪 test: Add detection accuracy benchmarks
♻️ refactor: Simplify pipeline orchestration
```

Prefix types:
- `✨ feat:` - New feature
- `🐛 fix:` - Bug fix
- `📝 docs:` - Documentation
- `🧪 test:` - Tests
- `♻️ refactor:` - Code refactoring
- `⚡ perf:` - Performance improvement

## Review Process

All submissions go through:
1. Automated tests
2. Code review
3. Integration checks
4. Performance benchmarks

## Questions?

- Check [`docs/`](../docs/) for existing documentation
- Review past issues and PRs
- Open a discussion issue

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for making ADFRTOD better! 🚁
