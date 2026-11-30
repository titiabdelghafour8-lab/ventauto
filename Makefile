PY ?= python
MODEL := model
GEN := docs/generated
SRC := docs/sources

.PHONY: check lint type test model images quality docs render report

check: lint type test model images quality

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

quality:
	$(PY) -m merise quality $(GEN) $(SRC) --details

images:
	$(PY) -m merise render $(GEN) $(SRC) -o docs/diagrams --check

render: docs
	$(PY) -m merise render $(GEN) $(SRC) -o docs/diagrams

report:
	$(PY) -m report build report/etape1.yaml
