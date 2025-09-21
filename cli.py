import argparse
import sys
from datetime import date, timedelta

from format import output_data
from intervals import get_activities, get_power_curves, get_wellness


def get_last_week_dates():
    today = date.today()
    oldest = today - timedelta(days=7)
    return oldest.isoformat(), today.isoformat()


async def cmd_activities(args):
    oldest, newest = get_last_week_dates()
    oldest = args.oldest or oldest
    newest = args.newest or newest

    data = await get_activities(args.api_key, args.athlete_id, oldest, newest, args.verbose)
    output_data(data, args.out)


async def cmd_wellness(args):
    oldest, newest = get_last_week_dates()
    oldest = args.oldest or oldest
    newest = args.newest or newest

    data = await get_wellness(args.api_key, args.athlete_id, oldest, newest, args.cols, args.verbose)
    output_data(data, args.out)


async def cmd_fitness_curve(args):
    oldest, newest = get_last_week_dates()
    oldest = args.oldest or oldest
    newest = args.newest or newest

    fitness_cols = "ctl,atl,eftp,rampRate,load7d,load28d"
    data = await get_wellness(args.api_key, args.athlete_id, oldest, newest, fitness_cols, args.verbose)
    output_data(data, args.out)


async def cmd_power_curve(args):
    data = await get_power_curves(args.api_key, args.athlete_id, args.curves, args.type, args.verbose)
    output_data(data, args.out)


def create_parser():
    parser = argparse.ArgumentParser(description="Intervals.icu CLI")

    parser.add_argument("--athlete-id", help="Athlete ID (default: env or 0)")
    parser.add_argument("--out", help="Output file path (default: env or stdout)")
    parser.add_argument("--verbose", action="store_true", help="Extra request logging")
    parser.add_argument("--env-file", default=".env", help="Custom .env path (default: .env)")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    activities_parser = subparsers.add_parser("activities", help="Fetch activities in date range")
    activities_parser.add_argument("--oldest", help="Oldest date (YYYY-MM-DD, default: last week)")
    activities_parser.add_argument("--newest", help="Newest date (YYYY-MM-DD, default: today)")

    wellness_parser = subparsers.add_parser("wellness", help="Fetch wellness data in date range")
    wellness_parser.add_argument("--oldest", help="Oldest date (YYYY-MM-DD, default: last week)")
    wellness_parser.add_argument("--newest", help="Newest date (YYYY-MM-DD, default: today)")
    wellness_parser.add_argument("--cols", help="Comma-separated wellness columns")

    fitness_parser = subparsers.add_parser("fitness-curve", help="Convenience alias for wellness with fitness columns")
    fitness_parser.add_argument("--oldest", help="Oldest date (YYYY-MM-DD, default: last week)")
    fitness_parser.add_argument("--newest", help="Newest date (YYYY-MM-DD, default: today)")

    power_parser = subparsers.add_parser("power-curve", help="Fetch power curves")
    power_parser.add_argument("--curves", required=True, help="Curves period (7d|28d|84d|1y|all)")
    power_parser.add_argument("--type", default="Ride", help="Sport type (default: Ride)")

    return parser


def prepare_args(args, config):
    api_key = config["api_key"]
    if not api_key:
        print("Error: INTERVALS_API_KEY is required", file=sys.stderr)
        sys.exit(1)

    args.api_key = api_key
    args.athlete_id = args.athlete_id or config["athlete_id"]
    args.out = args.out or config["out"] or None

    return args


async def execute_command(args):
    if args.command == "activities":
        await cmd_activities(args)
    elif args.command == "wellness":
        await cmd_wellness(args)
    elif args.command == "fitness-curve":
        await cmd_fitness_curve(args)
    elif args.command == "power-curve":
        await cmd_power_curve(args)
    else:
        raise ValueError(f"Unknown command: {args.command}")