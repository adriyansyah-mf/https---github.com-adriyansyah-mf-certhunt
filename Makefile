.PHONY: help up down logs build clean restart backend-logs frontend-logs worker-logs

help:
	@echo "Available commands:"
	@echo "  make up           - Start all services"
	@echo "  make down         - Stop all services"
	@echo "  make logs         - View logs from all services"
	@echo "  make build        - Build all Docker images"
	@echo "  make clean        - Remove all containers and volumes"
	@echo "  make restart      - Restart all services"
	@echo "  make backend-logs - View backend logs"
	@echo "  make frontend-logs - View frontend logs"
	@echo "  make worker-logs  - View certstream worker logs"

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

build:
	docker-compose build

clean:
	docker-compose down -v
	docker system prune -f

restart:
	docker-compose restart

backend-logs:
	docker-compose logs -f backend

frontend-logs:
	docker-compose logs -f frontend

worker-logs:
	docker-compose logs -f certstream-worker
