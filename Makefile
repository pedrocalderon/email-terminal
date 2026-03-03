.PHONY: help install test lint format clean sync run

help:
	@echo "Email Terminal - Available commands:"
	@echo ""
	@echo "  make install    - Install dependencies"
	@echo "  make test       - Run tests"
	@echo "  make lint       - Run linters"
	@echo "  make format     - Format code with black"
	@echo "  make clean      - Clean cache and temp files"
	@echo "  make sync       - Sync emails (requires EMAIL env var)"
	@echo "  make run        - Run application (requires EMAIL env var)"
	@echo ""

install:
	@echo "Installing dependencies..."
	pip install -r requirements.txt
	@echo "✓ Installation complete"

test:
	@echo "Running tests..."
	pytest tests/ -v

lint:
	@echo "Running linters..."
	mypy src/

format:
	@echo "Formatting code..."
	black src/

clean:
	@echo "Cleaning cache and temp files..."
	rm -rf cache/*
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	@echo "✓ Clean complete"

sync:
	@if [ -z "$(EMAIL)" ]; then \
		echo "Error: EMAIL environment variable not set"; \
		echo "Usage: make sync EMAIL=your.email@gmail.com"; \
		exit 1; \
	fi
	@echo "Syncing $(EMAIL)..."
	python -m src.main $(EMAIL) --sync-only

run:
	@if [ -z "$(EMAIL)" ]; then \
		echo "Error: EMAIL environment variable not set"; \
		echo "Usage: make run EMAIL=your.email@gmail.com"; \
		exit 1; \
	fi
	@echo "Starting Email Terminal for $(EMAIL)..."
	python -m src.main $(EMAIL)

auth:
	@if [ -z "$(EMAIL)" ]; then \
		echo "Error: EMAIL environment variable not set"; \
		echo "Usage: make auth EMAIL=your.email@gmail.com"; \
		exit 1; \
	fi
	@echo "Authenticating $(EMAIL)..."
	python -m src.main $(EMAIL) --auth
