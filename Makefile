.PHONY: help install test run lint format clean

# Default target
help:
	@echo "Available commands:"
	@echo "  install  - Install dependencies"
	@echo "  test     - Run tests"
	@echo "  run      - Start server"
	@echo "  lint     - Run linting"
	@echo "  format   - Format code"
	@echo "  clean    - Clean build artifacts"

# Install dependencies
install:
	pip install -r requirements/base.txt
	pip install -r requirements/dev.txt

# Run tests
test:
	pytest tests/ -v

# Start development server
run:
	python3 src/main.py

# Run linting
lint:
	flake8 src/ tests/
	mypy src/

# Format code
format:
	black src/ tests/

# Clean build artifacts
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete

# Full development setup
dev-setup: install
	@echo "Development environment setup complete!"

# Run health check
health:
	python3 -c "from src.utils.hardware import detect_hardware; import json; print(json.dumps(detect_hardware(), indent=2))"
