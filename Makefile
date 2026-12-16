.PHONY: install up down backfill dbt report test lint

install:
	pip install -r requirements-dev.txt

up:
	docker compose up -d --build

down:
	docker compose down

backfill:
	python -m scripts.backfill --days 30

dbt:
	cd dbt && dbt build --profiles-dir .

report:
	python -m scripts.report

test:
	pytest -q

lint:
	ruff check . && ruff format --check .
