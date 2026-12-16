VENV = .venv
PYTHON = $(VENV)/bin/python
PIP = $(VENV)/bin/pip

setup:
	python3 -m venv .venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

predict:
	$(PYTHON) predict.py

train:
	$(PYTHON) training.py

plot:
	$(PYTHON) plotting.py

clean:
	rm -rf $(VENV)

.PHONY: setup predict train plot clean