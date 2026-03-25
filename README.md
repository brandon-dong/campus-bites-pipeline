# Campus Bites Pipeline

Local Postgres database for analyzing Campus Bites order data, powered by Docker.

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

## Quick Start

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd campus-bites-pipeline

# 2. Start the database
docker-compose up -d

# 3. Wait a few seconds for Postgres to initialize, then connect
psql postgresql://postgres:postgres@localhost:5432/campus_bites
```

The first time you run `docker-compose up`, Docker will:
1. Pull the Postgres 16 image
2. Create the `campus_bites` database
3. Run `init.sql`, which creates the `orders` table and loads the CSV

On subsequent restarts, the data is already in the named volume — the CSV is **not** re-imported.

## Connecting

| Setting  | Value       |
|----------|-------------|
| Host     | `localhost` |
| Port     | `5432`      |
| Database | `campus_bites` |
| User     | `postgres`  |
| Password | `postgres`  |

**psql (terminal):**
```bash
psql postgresql://postgres:postgres@localhost:5432/campus_bites
```

**GUI clients** (TablePlus, DBeaver, DataGrip): use the settings above.

## Schema

### `orders`

| Column              | Type           | Description                        |
|---------------------|----------------|------------------------------------|
| `order_id`          | INTEGER (PK)   | Unique order identifier            |
| `order_date`        | DATE           | Date the order was placed          |
| `order_time`        | TIME           | Time the order was placed          |
| `customer_segment`  | TEXT           | Customer type (e.g. Grad Student)  |
| `order_value`       | NUMERIC(10,2)  | Total order value in dollars       |
| `cuisine_type`      | TEXT           | Type of cuisine ordered            |
| `delivery_time_mins`| INTEGER        | Delivery duration in minutes       |
| `promo_code_used`   | TEXT           | Whether a promo code was used      |
| `is_reorder`        | TEXT           | Whether this is a repeat order     |

## Example Queries

```sql
-- Total orders and revenue
SELECT COUNT(*) AS total_orders, ROUND(SUM(order_value), 2) AS total_revenue
FROM orders;

-- Average order value by customer segment
SELECT customer_segment, ROUND(AVG(order_value), 2) AS avg_order_value
FROM orders
GROUP BY customer_segment
ORDER BY avg_order_value DESC;

-- Most popular cuisine types
SELECT cuisine_type, COUNT(*) AS order_count
FROM orders
GROUP BY cuisine_type
ORDER BY order_count DESC;

-- Average delivery time by cuisine
SELECT cuisine_type, ROUND(AVG(delivery_time_mins), 1) AS avg_delivery_mins
FROM orders
GROUP BY cuisine_type
ORDER BY avg_delivery_mins;

-- Promo code usage rate
SELECT promo_code_used, COUNT(*) AS count,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM orders
GROUP BY promo_code_used;
```

## Stopping / Resetting

```bash
# Stop the container (data is preserved in the volume)
docker-compose down

# Stop AND delete all data (forces a fresh import on next startup)
docker-compose down -v
```
