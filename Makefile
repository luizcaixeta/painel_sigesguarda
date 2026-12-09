SHELL := /bin/bash
.DEFAULT_GOAL := help

-include .env

PY_DIR ?= pipelines
PYTHON ?= poetry run python
PIPELINES := cd $(PY_DIR) && $(PYTHON) -m

MIGRATIONS_DIR ?= db/migrations
steps ?= 1

SIGESGUARDA_DATABASE.SSL_MODE ?= disable
SIGESGUARDA_DB_DSN ?=postgres://$(SIGESGUARDA_DATABASE.USER):$(SIGESGUARDA_DATABASE.PASSWORD)@$(SIGESGUARDA_DATABASE.HOST):$(SIGESGUARDA_DATABASE.PORT)/$(SIGESGUARDA_DATABASE.NAME)?sslmode=$(SIGESGUARDA_DATABASE.SSL_MODE)
export SIGESGUARDA_DB_DSN

.PHONY: help lint test check \
		python-install python-lint python-test \
		sigesguarda-check-update \
		sigesguarda-download \
		ibge-download-2010 \
		ibge-download-2022 \
		migrations-new migrations-up migrations-down migrations-status confirm \
		bronze \
		bronze-load \
		bronze-load-sigesguarda \
		bronze-load-ibge2010 \
		bronze-load-ibge2022 \
		silver-load \
		silver-load-sigesguarda \
		silver-load-ibge2010 \
		silver-load-ibge2022 \
		gold-build \
		gold-load \
		gold-load-ml-features \
		train \
		load_future_features \
		publish_forecast

help: ## Show available commands
	@awk 'BEGIN {FS = ":.*##"; printf "Available commands:\n"} /^[a-zA-Z0-9_.-]+:.*##/ {printf "  %-22s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

lint: python-lint ## Run linters

test: python-test ## Run tests

check: lint test ## Run lint and tests

python-install: ## Install pipelines dependencies with Poetry
	cd $(PY_DIR) && poetry install

python-lint: ## Run Python lint checks
	cd $(PY_DIR) && $(PYTHON) -m ruff check .
	cd $(PY_DIR) && $(PYTHON) -m ruff format --check .

python-test: ## Run Python tests
	cd $(PY_DIR) && $(PYTHON) -m pytest

sigesguarda-check-update: ## Check if a newer SIGESGUARDA file is available without downloading
	$(PIPELINES) sigesguarda.bronze.download --check-only

sigesguarda-download: ## Download latest SIGESGUARDA data if updated
	$(PIPELINES) sigesguarda.bronze.download

ibge-download-2010: ## Download IBGE 2010 data
	$(PIPELINES) ibge.bronze.download_2010

ibge-download-2022: ## Download IBGE 2022 data
	$(PIPELINES) ibge.bronze.download_2022

bronze: sigesguarda-download ibge-download-2010 ibge-download-2022 ## Run all bronze scripts

confirm:
	@printf 'Are you sure? [y/N] '; \
	read ans; \
	[ "$${ans:-N}" = y ]

migrations-new: ## Create migration. Usage: make migrations-new name=create_table
	@test -n "$(name)" || (echo "Usage: make migrations-new name=migration_name" && exit 1)
	tern new -m $(MIGRATIONS_DIR) $(name)

migrations-up: confirm ## Apply all pending migrations
	tern migrate -m $(MIGRATIONS_DIR) --conn-string "$(SIGESGUARDA_DB_DSN)"

migrations-down: confirm ## Roll back migrations. Usage: make migrations-down steps=1
	tern migrate -m $(MIGRATIONS_DIR) --conn-string "$(SIGESGUARDA_DB_DSN)" -d -$(steps)

migrations-status: ## Show migration status
	tern status -m $(MIGRATIONS_DIR) --conn-string "$(SIGESGUARDA_DB_DSN)"

bronze-load: ## Load all bronze CSV files into PostgreSQL
	$(PIPELINES) common.load_bronze --dsn "$(SIGESGUARDA_DB_DSN)"

bronze-load-sigesguarda: ## Load SIGESGUARDA bronze CSV files
	$(PIPELINES) common.load_bronze --source sigesguarda --dsn "$(SIGESGUARDA_DB_DSN)"

bronze-load-ibge2010: ## Load IBGE 2010 bronze CSV files
	$(PIPELINES) common.load_bronze --source ibge2010 --dsn "$(SIGESGUARDA_DB_DSN)"

bronze-load-ibge2022: ## Load IBGE 2022 bronze CSV files
	$(PIPELINES) common.load_bronze --source ibge2022 --dsn "$(SIGESGUARDA_DB_DSN)"

silver-load: ## Build all silver Parquet datasets and load them into PostgreSQL
	$(PIPELINES) sigesguarda.silver.build
	$(PIPELINES) ibge.silver.build_2010
	$(PIPELINES) ibge.silver.build_2022
	$(PIPELINES) common.load_silver --source all --dsn "$(SIGESGUARDA_DB_DSN)"

silver-load-sigesguarda: ## Build SIGESGUARDA silver Parquet dataset and load it into PostgreSQL
	$(PIPELINES) sigesguarda.silver.build
	$(PIPELINES) common.load_silver --source sigesguarda --dsn "$(SIGESGUARDA_DB_DSN)"

silver-load-ibge2010: ## Build IBGE 2010 silver Parquet dataset and load it into PostgreSQL
	$(PIPELINES) ibge.silver.build_2010
	$(PIPELINES) common.load_silver --source ibge2010 --dsn "$(SIGESGUARDA_DB_DSN)"

silver-load-ibge2022: ## Build IBGE 2022 silver Parquet dataset and load it into PostgreSQL
	$(PIPELINES) ibge.silver.build_2022
	$(PIPELINES) common.load_silver --source ibge2022 --dsn "$(SIGESGUARDA_DB_DSN)"

gold-build: ## Build all gold Parquet datasets
	$(PIPELINES) gold.run --source all

gold-load: ## Build all gold Parquet datasets and load them into PostgreSQL
	$(PIPELINES) gold.run --source all
	$(PIPELINES) gold.load_gold_to_postgres --source all --dsn "$(SIGESGUARDA_DB_DSN)"

gold-load-ml-features: ## Build ML features gold Parquet dataset and load it into PostgreSQL
	$(PIPELINES) gold.run --source ml_features
	$(PIPELINES) gold.load_gold_to_postgres --source ml_features --dsn "$(SIGESGUARDA_DB_DSN)"

train: ## Train the model using data from the gold layer
	$(PIPELINES) sigesguarda.modeling.train

load_future_features: ## Load features for month + 1
	$(PIPELINES) sigesguarda.modeling.future_features

publish_forecast: ## Returns the model's forecasts for the last month + 1
	$(PIPELINES) sigesguarda.modeling.publish_forecast
