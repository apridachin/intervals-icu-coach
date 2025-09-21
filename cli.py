import asyncio
import argparse
import sys
from datetime import date, timedelta

from analytics import analyze_totals
from config import load_config
from format import output_data
from intervals import (
    get_activities, get_activity_hr_curve, get_activity_hr_histogram, get_activity_intervals,
    get_activity_power_curve, get_activity_power_histogram, get_activity_route, get_activity_weather,
    get_athlete_summary, get_events, get_hr_curves, get_hr_load_model, get_power_curves,
    get_power_hr_curve, get_weather_forecast, get_wellness
)


def get_last_week_dates():
    today = date.today()
    oldest = today - timedelta(days=7)
    return oldest.isoformat(), today.isoformat()


async def cmd_activities(args):
    oldest, newest = get_last_week_dates()
    oldest = args.oldest or oldest
    newest = args.newest or newest

    data = await get_activities(oldest, newest)
    output_data(data, args.out)


async def cmd_wellness(args):
    oldest, newest = get_last_week_dates()
    oldest = args.oldest or oldest
    newest = args.newest or newest

    data = await get_wellness(oldest, newest, args.cols)
    output_data(data, args.out)


async def cmd_fitness(args):
    oldest, newest = get_last_week_dates()
    oldest = args.oldest or oldest
    newest = args.newest or newest

    fitness_cols = "ctl,atl,eftp,rampRate,load7d,load28d"
    data = await get_wellness(oldest, newest, fitness_cols)
    output_data(data, args.out)


async def cmd_power_curve(args):
    data = await get_power_curves(args.curves, args.type)
    output_data(data, args.out)


async def cmd_totals(args):
    oldest, newest = get_last_week_dates()
    oldest = args.oldest or oldest
    newest = args.newest or newest

    raw_data = await get_athlete_summary(oldest, newest)
    analyzed_data = analyze_totals(raw_data)

    result = {
        "period": {"start": oldest, "end": newest},
        "raw_summary": raw_data,
        "analysis": analyzed_data
    }

    output_data(result, args.out)


async def cmd_hr_curves(args):
    data = await get_hr_curves(args.curves, args.type)
    output_data(data, args.out)


async def cmd_power_hr_curve(args):
    oldest, newest = get_last_week_dates()
    oldest = args.oldest or oldest
    newest = args.newest or newest

    data = await get_power_hr_curve(oldest, newest)
    output_data(data, args.out)


async def cmd_activity_intervals(args):
    data = await get_activity_intervals(args.activity_id)
    output_data(data, args.out)


async def cmd_activity_weather(args):
    data = await get_activity_weather(args.activity_id)
    output_data(data, args.out)


async def cmd_activity_route(args):
    data = await get_activity_route(args.activity_id)
    output_data(data, args.out)


async def cmd_activity_power_curve(args):
    data = await get_activity_power_curve(args.activity_id)
    output_data(data, args.out)


async def cmd_activity_hr_curve(args):
    data = await get_activity_hr_curve(args.activity_id)
    output_data(data, args.out)


async def cmd_activity_power_histogram(args):
    data = await get_activity_power_histogram(args.activity_id)
    output_data(data, args.out)


async def cmd_activity_hr_histogram(args):
    data = await get_activity_hr_histogram(args.activity_id)
    output_data(data, args.out)


async def cmd_hr_load_model(args):
    data = await get_hr_load_model()
    output_data(data, args.out)




async def cmd_weather_forecast(args):
    data = await get_weather_forecast()
    output_data(data, args.out)


async def cmd_events(args):
    oldest, newest = get_last_week_dates()
    oldest = args.oldest or oldest
    newest = args.newest or newest

    data = await get_events(oldest, newest)
    output_data(data, args.out)


def create_parser():
    parser = argparse.ArgumentParser(description="Intervals.icu CLI")

    parser.add_argument("--out", help="Output file path (default: env or stdout)")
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
    power_parser.add_argument("--curves", default="7d", help="Curves period (7d|28d|84d|1y|all)")
    power_parser.add_argument("--type", default="Ride", help="Sport type (default: Ride)")

    totals_parser = subparsers.add_parser("totals", help="Fetch weekly/period totals with zones and stats")
    totals_parser.add_argument("--oldest", help="Oldest date (YYYY-MM-DD, default: last week)")
    totals_parser.add_argument("--newest", help="Newest date (YYYY-MM-DD, default: today)")

    hr_curves_parser = subparsers.add_parser("hr-curves", help="Fetch heart rate curves")
    hr_curves_parser.add_argument("--curves", default="7d", help="Curves period (7d|28d|84d|1y|all)")
    hr_curves_parser.add_argument("--type", default="Ride", help="Sport type (default: Ride)")

    power_hr_parser = subparsers.add_parser("power-hr-curve", help="Fetch power-heart rate curves")
    power_hr_parser.add_argument("--oldest", help="Oldest date (YYYY-MM-DD, default: last week)")
    power_hr_parser.add_argument("--newest", help="Newest date (YYYY-MM-DD, default: today)")

    activity_intervals_parser = subparsers.add_parser("activity-intervals", help="Fetch intervals for specific activity")
    activity_intervals_parser.add_argument("--activity-id", required=True, help="Activity ID")

    activity_weather_parser = subparsers.add_parser("activity-weather", help="Fetch weather for specific activity")
    activity_weather_parser.add_argument("--activity-id", required=True, help="Activity ID")

    activity_route_parser = subparsers.add_parser("activity-route", help="Fetch route for specific activity")
    activity_route_parser.add_argument("--activity-id", required=True, help="Activity ID")

    subparsers.add_parser("weather", help="Fetch weather forecast")

    events_parser = subparsers.add_parser("events", help="Fetch events (races and workouts)")
    events_parser.add_argument("--oldest", help="Oldest date (YYYY-MM-DD, default: last week)")
    events_parser.add_argument("--newest", help="Newest date (YYYY-MM-DD, default: today)")

    activity_power_curve_parser = subparsers.add_parser("activity-power-curve", help="Fetch power curve for specific activity")
    activity_power_curve_parser.add_argument("--activity-id", required=True, help="Activity ID")

    activity_hr_curve_parser = subparsers.add_parser("activity-hr-curve", help="Fetch HR curve for specific activity")
    activity_hr_curve_parser.add_argument("--activity-id", required=True, help="Activity ID")

    activity_power_histogram_parser = subparsers.add_parser("activity-power-histogram", help="Fetch power histogram for specific activity")
    activity_power_histogram_parser.add_argument("--activity-id", required=True, help="Activity ID")

    activity_hr_histogram_parser = subparsers.add_parser("activity-hr-histogram", help="Fetch HR histogram for specific activity")
    activity_hr_histogram_parser.add_argument("--activity-id", required=True, help="Activity ID")

    subparsers.add_parser("hr-load-model", help="Fetch HR load model configuration")

    return parser


def prepare_args(args, config):
    if not config["intervals_api_key"]:
        print("Error: INTERVALS_API_KEY is required", file=sys.stderr)
        sys.exit(1)

    args.out = args.out or config["out"] or None

    return args


async def execute_command(args):
    if args.command == "totals":
        await cmd_totals(args)
    elif args.command == "activities":
        await cmd_activities(args)
    elif args.command == "wellness":
        await cmd_wellness(args)
    elif args.command == "fitness":
        await cmd_fitness(args)
    elif args.command == "power-curve":
        await cmd_power_curve(args)
    elif args.command == "hr-curves":
        await cmd_hr_curves(args)
    elif args.command == "power-hr-curve":
        await cmd_power_hr_curve(args)
    elif args.command == "activity-intervals":
        await cmd_activity_intervals(args)
    elif args.command == "activity-weather":
        await cmd_activity_weather(args)
    elif args.command == "activity-route":
        await cmd_activity_route(args)
    elif args.command == "weather":
        await cmd_weather_forecast(args)
    elif args.command == "events":
        await cmd_events(args)
    elif args.command == "activity-power-curve":
        await cmd_activity_power_curve(args)
    elif args.command == "activity-hr-curve":
        await cmd_activity_hr_curve(args)
    elif args.command == "activity-power-histogram":
        await cmd_activity_power_histogram(args)
    elif args.command == "activity-hr-histogram":
        await cmd_activity_hr_histogram(args)
    elif args.command == "hr-load-model":
        await cmd_hr_load_model(args)
    else:
        raise ValueError(f"Unknown command: {args.command}")

    
async def main():
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    config = load_config()
    args = prepare_args(args, config)

    try:
        await execute_command(args)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())