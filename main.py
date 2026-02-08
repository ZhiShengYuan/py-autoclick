#!/usr/bin/env python3
"""Entry point for the Auto Video Play Monitor."""

import argparse
import sys

from monitor import Monitor


def main():
    """Parse arguments and run the monitor."""
    parser = argparse.ArgumentParser(
        description="Monitor screen for video pause button and auto-click to resume"
    )
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to configuration file (default: config.yaml)"
    )

    args = parser.parse_args()

    try:
        monitor = Monitor(config_path=args.config)
        monitor.run()
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
