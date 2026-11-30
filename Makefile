PY ?= python
MODEL := model
GEN := docs/generated

.PHONY: check lint type test model docs render

check: lint type test model

lint:
	$(PY) -m ruff check tools tests
	$(PY) -m ruff format --check tools tests

type:
	$(PY) -m mypy

test:
	$(PY) -m pytest --cov --cov-report=term-missing

model:
	$(PY) -m merise check $(MODEL) --strict
	$(PY) -m merise build $(MODEL) $(GEN) --check --strict

docs:
	$(PY) -m merise build $(MODEL) $(GEN)

render: docs
	$(PY) -m merise render $(GEN) build/diagrams
