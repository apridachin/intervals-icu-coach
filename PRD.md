# Intervals.icu CLI

A tinн CLI that pulls your Intervals.icu data and outputs **JSON**, **CSV**, or **Markdown**.

> **Stack**: Python · `aiohttp` · `python-dotenv` · `uv` · `ruff`

---

## 1) What it does

* **Activities** within a date range (raw, as returned by the API)
* **Wellness** within a date range (columns you request, e.g., `ctl, atl, eftp, …`)
* **Fitness curve**: convenience alias to fetch wellness columns only (still raw)
* **Power curve** for a window and sport type (raw)

---

## 2) Quickstart

```bash
# 1) Create a .env with your API key (see §4)
cp .env.example .env && $EDITOR .env

# 2) Run any command via uv (no venv ceremony):
uv run ./intervals_cli.py --help
```

> If you prefer to install deps once: `uv add aiohttp python-dotenv` (and optionally `uv add --dev ruff`).

---

## 3) Commands

All commands support **global flags** and environment defaults (see §4 & §5).

### 3.1 `activities`

Fetch activities in a date window.

**Args**

* `--oldest YYYY-MM-DD`
* `--newest YYYY-MM-DD`

**Notes**

* If you pick `--format csv`, the CLI calls the API’s `.csv` endpoint and streams it untouched (unless `--raw=false` forces normalization).

---

### 3.2 `wellness`

Fetch wellness rows in a date window.

**Args**

* `--oldest YYYY-MM-DD`
* `--newest YYYY-MM-DD`
* `--cols ctl,atl,eftp,rampRate,...` (optional)

---

### 3.3 `fitness-curve`

Convenience alias for wellness with the common fitness columns. No extra calculations.

**Args**

* `--oldest YYYY-MM-DD`
* `--newest YYYY-MM-DD`

---

### 3.4 `power-curve`

Fetch power curves for a window and sport type.

**Args**

* `--curves 7d|28d|84d|1y|all` (free-form string passed through)
* `--type Ride|Run|...` (default `Ride`)

---

## 4) Configuration (.env)

Create a `.env` in the project root (or working directory). All flags can be provided as env vars; flags override env.

```dotenv
# required
INTERVALS_API_KEY=xxxxx

# optional defaults
INTERVALS_ATHLETE_ID=0        # 0 = "me"
INTERVALS_FORMAT=json         # json|csv|md
INTERVALS_OUT=                # path; empty = stdout
```

> Authentication uses HTTP Basic with username **`API_KEY`** and password = your key. (Yes, the username literal is "API\_KEY").

---

## 5) Global flags

* `--athlete-id` (default: env or `0`)
* `--format json|csv|md` (default: env or `json`)
* `--out <path>` (default: env or stdout)
* `--raw` (stream API responses untouched when possible; especially for CSV)
* `--verbose` (extra request logging)
* `--env-file <path>` (custom .env path; default is `.env`)

---

## 6) Output formats

* **JSON**: emit API JSON as-is.
* **CSV**: when available, use API `.csv` endpoints and stream.
* **Markdown**: render a simple table from JSON rows (no added/derived columns).

---

## 7) Examples

```bash
# Activities for Q1 2025 as server CSV
touch .env && echo "INTERVALS_API_KEY=..." >> .env
uv run ./intervals_cli.py \
  activities --oldest 2025-01-01 --newest 2025-03-31 \
  --format csv --out q1_activities.csv

# Wellness (CTL/ATL/eFTP) as JSON
uv run ./intervals_cli.py \
  wellness --oldest 2025-06-01 --newest 2025-06-30 \
  --cols ctl,atl,eftp --format json

# Fitness curve (just wellness convenience)
uv run ./intervals_cli.py \
  fitness-curve --oldest 2025-01-01 --newest 2025-09-01 --format md

# Power curve for last 84 days (Ride)
uv run ./intervals_cli.py \
  power-curve --curves 84d --type Ride --format json
```

---

## 8) Logging & errors

* **401/403**: verify API key and that the username is exactly `API_KEY`.
* **Large date ranges**: the CLI may auto-slice into monthly windows to keep requests reliable.
* **Data source restrictions**: if the API omits some fields due to source limitations (e.g., provider restrictions), the CLI logs a warning and streams what’s available.

---

## 9) Project structure (minimal)

```
intervals_cli/
  README.md              # this file
  .env.example
  intervals_cli.py       # single-file CLI entrypoint
```

> Keep it single-file to stay small. If it grows, split into `api/`, `commands/`, and `formatters/` modules.

---

## 10) Dev workflow (uv + ruff)

**Initialize**

```bash
uv init                 # optional if starting fresh
uv add aiohttp python-dotenv
uv add --dev ruff
```

**Lint**

```bash
uv run ruff check .
uv run ruff format .   # if you enable ruff formatter
```

**Optional `pyproject.toml` snippet for ruff**

```toml
[tool.ruff]
line-length = 100
extend-select = ["I", "UP", "B", "F"]

[tool.ruff.lint.isort]
known-first-party = ["intervals_cli"]
```

---

## 11) Limitations / FAQ

* **Weekly & Totals**: There’s no dedicated server endpoint returning those rollups.
* **Markdown tables**: For very wide datasets, Markdown will truncate visually in some viewers—prefer JSON/CSV for machine use.
* **Time zones**: The CLI doesn’t transform timestamps; it streams what the API returns.

