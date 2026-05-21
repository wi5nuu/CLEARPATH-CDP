.PHONY: setup build up down restart logs test migrate seed clean help

help:		## Tampilkan daftar perintah
	@echo "CLEARPATH CDP - Make Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup:		## Generate RSA keypair + copy .env.example ke .env
	@echo "Generating RSA keypair for JWT..."
	@mkdir -p backend/keys
	@openssl genrsa -out backend/keys/private.pem 2048
	@openssl rsa -in backend/keys/private.pem -pubout -out backend/keys/public.pem
	@echo "Generating SSL certificate for Nginx..."
	@mkdir -p nginx/ssl
	@openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
		-keyout nginx/ssl/localhost.key \
		-out nginx/ssl/localhost.crt \
		-subj "/CN=localhost/O=ClearpathCDP/C=ID"
	@echo "Copying .env.example to .env..."
	@cp .env.example .env
	@echo "Setup complete! Please edit .env with your configuration."

build:		## docker compose build --no-cache
	docker compose build --no-cache

up:		## docker compose up -d
	docker compose up -d

down:		## docker compose down
	docker compose down

restart:	## docker compose restart
	docker compose restart

logs:		## docker compose logs -f --tail=100
	docker compose logs -f --tail=100

logs-api:	## docker compose logs -f api
	docker compose logs -f api

logs-worker:	## docker compose logs -f celery_worker
	docker compose logs -f celery_worker

migrate:	## docker compose exec api alembic upgrade head
	docker compose exec api alembic upgrade head

seed:		## docker compose exec api python -m app.scripts.seed_data
	docker compose exec api python -m app.scripts.seed_data

test:		## docker compose exec api pytest tests/ -v --cov=app --cov-report=term-missing
	docker compose exec api pytest tests/ -v --cov=app --cov-report=term-missing

test-ocr:	## docker compose exec api pytest tests/test_ocr_service.py -v
	docker compose exec api pytest tests/test_ocr_service.py -v

lint:		## docker compose exec api ruff check app/
	docker compose exec api ruff check app/

format:		## docker compose exec api ruff format app/
	docker compose exec api ruff format app/

shell-api:	## docker compose exec api bash
	docker compose exec api bash

shell-db:	## docker compose exec postgres psql -U cdp_user -d clearpath_cdp
	docker compose exec postgres psql -U cdp_user -d clearpath_cdp

clean:		## docker compose down -v --remove-orphans (HAPUS SEMUA DATA!)
	docker compose down -v --remove-orphans

reset:		## make clean && make build && make up && make migrate && make seed
	@echo "This will delete all data and reset the system. Are you sure? [y/N]"
	@read -r confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		make clean; \
		make build; \
		make up; \
		sleep 10; \
		make migrate; \
		make seed; \
	else \
		echo "Reset cancelled."; \
	fi

status:		## docker compose ps
	docker compose ps

health:		## Cek health semua service
	@echo "Checking service health..."
	@docker compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}"
