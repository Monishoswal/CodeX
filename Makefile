.PHONY: dev test lint check clean e2e

dev:
	python scripts/runner.py dev

test:
	python scripts/runner.py test

lint:
	python scripts/runner.py lint

check:
	python scripts/runner.py check

e2e:
	python scripts/runner.py e2e

clean:
	python scripts/runner.py clean
