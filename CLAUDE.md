# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Campus Bites Pipeline is a local PostgreSQL data infrastructure for analyzing campus food delivery order data. It uses Docker to run PostgreSQL 16 with a single table (`campus_bites_orders`) pre-loaded from a CSV file.

## Common Commands

### Start / Stop the Database

```bash
# Start PostgreSQL in the background
docker-compose up -d

# Stop (data persisted in named volume)
docker-compose down

# Stop and wipe all data (triggers fresh CSV import on next start)
docker-compose down -v
```

### Connect to the Database

```bash
# Via psql directly
psql postgresql://postgres:postgres@localhost:5432/campus_bites

# Via Docker exec
docker exec -it campus_bites_db psql -U postgres -d campus_bites
```

### Load Data via Python

```bash
pip install -r requirements.txt
python load_data.py
```

## Architecture

```
docker-compose.yml
└─ PostgreSQL 16 container (campus_bites_db)
   ├─ Named volume: postgres_data  (persistent across restarts)
   ├─ Bind mount:   ./data/        (exposes CSV to container)
   └─ Init script:  data/init.sql  (runs once on first container creation)

data/
├─ campus_bites_orders.csv   # 1,132 rows of order data
├─ init.sql                  # Creates table + loads CSV via COPY
└─ init/
   ├─ 01_schema.sql          # Modular schema definition
   └─ 02_load_data.sql       # Modular data loading

load_data.py                 # Python alternative for loading CSV (truncates then re-inserts)
```

### Key Behaviors

- **First `docker-compose up`**: Creates the database, runs `data/init.sql`, loads CSV.
- **Subsequent restarts**: Named volume is reused; `init.sql` does NOT re-run.
- **`docker-compose down -v`**: Deletes the volume, forcing a full re-init on next start.
- **`load_data.py`**: Truncates the table then bulk-loads via PostgreSQL `COPY` — safe to run repeatedly.

## Database Connection

| Setting  | Value          |
|----------|----------------|
| Host     | localhost      |
| Port     | 5432           |
| Database | campus_bites   |
| User     | postgres       |
| Password | postgres       |

## Schema

**Table: `campus_bites_orders`**

| Column              | Type           | Notes                                      |
|---------------------|----------------|--------------------------------------------|
| order_id            | INT (PK)       |                                            |
| order_date          | DATE           |                                            |
| order_time          | TIME           |                                            |
| customer_segment    | TEXT           | Grad Student, Off-Campus, Greek Life, Dorm |
| order_value         | NUMERIC(10,2)  | USD                                        |
| cuisine_type        | TEXT           | Asian, Indian, Breakfast, Pizza, etc.      |
| delivery_time_mins  | INT            |                                            |
| promo_code_used     | TEXT           | Yes / No                                   |
| is_reorder          | TEXT           | Yes / No                                   |
