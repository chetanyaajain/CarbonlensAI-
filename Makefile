.PHONY: test demo api frontend dev worker

test:
	python3 -m unittest discover -s backend/tests -v

demo:
	python3 -m backend.ml.demo

api:
	uvicorn backend.app.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

worker:
	celery -A backend.tasks.analyze_report.celery_app worker --loglevel=info

dev:
	docker compose up --build

