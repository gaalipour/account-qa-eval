# Convenience targets. Activate a virtualenv first, e.g.:
#   python3 -m venv .venv && source .venv/bin/activate && make setup
.PHONY: setup test list demo ask

setup:
	pip install -U pip
	pip install -e ".[dev]"

test:
	pytest -q

list:
	python -m accountqa.cli --list

demo:
	python examples/run_baseline.py

# Usage: make ask ACCOUNT=hooli Q="How many open tickets?" [PROVIDER=openai]
ask:
	python -m accountqa.cli --account $(ACCOUNT) --question "$(Q)" --provider $(or $(PROVIDER),stub)
