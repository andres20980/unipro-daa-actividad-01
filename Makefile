# Makefile v1.0
PY ?= python3
VENV := .venv

.PHONY: all test bench plots clean

all: test bench plots

test:
	$(PY) -m unittest discover -s tests -v

bench:
	cd src && $(PY) bench.py

$(VENV)/bin/python:
	$(PY) -m venv $(VENV) && $(VENV)/bin/pip install -q -r requirements.txt

plots: $(VENV)/bin/python
	cd src && ../$(VENV)/bin/python plots.py

clean:
	rm -rf $(VENV) results/*.csv results/*.png results/ajuste.txt src/__pycache__ tests/__pycache__
