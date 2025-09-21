import asyncio
import sys

from cli import create_parser, prepare_args, execute_command
from config import load_config


async def main():
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    config = load_config(args.env_file)
    args = prepare_args(args, config)

    try:
        await execute_command(args)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())