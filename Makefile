.PHONY: install clean test example help

# Default target
help:
	@echo "Available targets:"
	@echo "  install  - Install dependencies and package"
	@echo "  clean    - Clean up generated files"
	@echo "  test     - Run tests"
	@echo "  example  - Run example relief generation"
	@echo "  help     - Show this help message"

# Install dependencies and package
install:
	pip install -r requirements.txt
	pip install -e .

# Clean up generated files
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.stl" -delete
	find . -type f -name "*.png" -delete
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf examples/sample_layers/

# Run tests (placeholder for when tests are added)
test:
	@echo "Tests not implemented yet"
	# python -m pytest tests/

# Run example
example:
	cd examples && python create_sample_relief.py

# Development setup
dev-install: install
	pip install pytest black flake8 mypy

# Format code
format:
	black .
	
# Lint code
lint:
	flake8 .
	mypy .
