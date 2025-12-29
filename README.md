# ICU Coach

AI-assisted coaching and data tooling on top of [Intervals.icu](https://intervals.icu). The project combines a Python CLI for pulling athlete data with a reasoning-heavy chat agent that writes personalized training blocks using live metrics fetched from Intervals.

## Highlights

- Pull wellness, power/HR curves, event lists, and per-activity analytics straight from the Intervals.icu API.
- Aggregate weekly reports that merge wellness trends, summaries, and raw activity data in one JSON payload.
- Streamlined JSON export flow — write to disk (`--out`) or inspect results inline.
- Interactive AI coach (`cli.py chat`) powered by OpenAI Responses API with structured tool calls to the Intervals endpoints.

## Requirements

- Python 3.13.1+
- OpenAI API key with access to `gpt-5-mini` (or adjust in `app/agent/chat.py`)
- Intervals.icu API key and the athlete ID you want to query
- `uv` or `pip` for dependency management (project is defined in `pyproject.toml`)

## Quick Start

```bash
git clone https://github.com/<you>/icu-coach.git
cd icu-coach
uv sync  # or: python -m venv .venv && source .venv/bin/activate && pip install -e .
```

Create a `.env` (read via `python-dotenv`) or export the variables manually:

| Variable | Purpose |
| --- | --- |
| `INTERVALS_API_KEY` | Your Intervals.icu personal API key |
| `INTERVALS_ATHLETE_ID` | Numeric athlete ID used in requests and chat context |
| `OPENAI_API_KEY` | OpenAI API key for the coaching agent |
| `INTERVALS_OUT` | Optional default output file path for CLI commands |

## CLI Usage

All commands live under `cli.py`. Run `python cli.py --help` to see the full list.

Common examples:

```bash
# Weekly combined report → stdout by default
python cli.py weekly-summary --oldest 2024-12-01 --newest 2024-12-08

# Write the same payload to a file
python cli.py weekly-summary --oldest 2024-12-01 --newest 2024-12-08 --out out/week.json

# Pull latest 7/28/84 day power curves for rides
python cli.py power-curve --curves 84d --type Ride

# Inspect a specific activity
python cli.py activity-hr-curve --activity-id 123456789
python cli.py activity-weather --activity-id 123456789
```

Every command is asynchronous behind the scenes but the CLI awaits the result and prints JSON via `app/format.py`. You can pass custom `--oldest/--newest` ISO dates; otherwise the helpers fall back to “last 7 days”.

### Weekly Snapshot Helper

`python cli.py weekly-summary` executes `get_weekly_summary()` which concurrently fetches wellness metrics (CTL/ATL, ramp rate, etc.), the athlete summary, and all activities for the window. The merged JSON is ideal for feeding analytics dashboards or the chat agent.

## AI Coaching Chat

Start the conversational assistant with:

```bash
python cli.py chat
```

Features:

- Conversation persistence under `~/.icu-coach/conversations.json`
- Streaming responses with reasoning traces and tool call notifications
- Automatic tool selection — the assistant calls any function declared in `app/agent/tools.py` to fetch the data it needs from Intervals.icu

The system prompt (see `app/agent/agent.py`) enforces a structured workflow: intake → macro overview → detailed week → monitoring guidance.

## Project Layout

- `app/agent/`: chat agent loop, prompt, tool definitions, local conversation storage, and Prompt Toolkit UI.
- `app/integrations/intervals.py`: thin async client for the Intervals.icu REST API, including helper combinators like `get_weekly_summary`.
- `app/integrations/openai.py`: wrappers around the OpenAI Responses & Conversations APIs with streaming support.
- `cli.py`: argparse-based command surface that wires the integrations and formats output.
- `data/`: sample exports (`api.json`, `icu_coach.db`) plus whatever JSON you write via `--out`.

## Development Tips

- Use `uv run ruff check` (or `ruff check`) to lint before committing.
- If you add new tools for the agent, decorate them with `@tool` in `app/agent/tools.py` so they’re automatically exposed to OpenAI.
- The CLI respects the optional `INTERVALS_OUT` env var; useful when scripting multiple exports.

## Troubleshooting

- `401 Unauthorized`: confirm `INTERVALS_API_KEY` matches the athlete ID you’re querying.
- `StreamingError` in chat: typically an OpenAI networking hiccup; retry (`clear` inside chat), or check that `OPENAI_API_KEY` and model access are valid.
- Empty CLI output: Intervals.icu returns an empty array when the date window has no data; expand the range or verify the athlete calendar.
