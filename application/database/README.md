# Database Setup Instructions (`sbsm.db`)

## Overview
The database uses **SQLite 3**, requiring zero external database server installation. Both the FastAPI web application and the SQL/Power BI analytics suite read from the exact same schema and synthetic baseline.

## Files in This Folder
- `schema.sql` — Relational DDL for all 11 tables and analytical indexes.
- `sample_inserts.sql` — Standalone SQL reference inserts for master tables + sample requests.
- `seed_database.py` — Deterministic Python generator that creates `sbsm.db` with all master records, demo users, **1,250 synthetic maintenance requests** (`2025-12-01` to `2026-11-30`), assignments, status history, resolution records, and notifications, AND exports the Power BI/Excel CSV dataset to `analytics/dataset/`.
- `er-diagram.md` & `data-dictionary.md` — Entity documentation.

## Setup Commands
From the project root (`Smart-Building-Service-Management/`):
```bash
python application/database/seed_database.py
```
This builds `application/database/sbsm.db` and exports `analytics/dataset/maintenance_requests_synthetic.csv` plus normalized dimension CSVs for Power BI.
