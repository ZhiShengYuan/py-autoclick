"""Main monitoring loop for detecting and clicking video play buttons."""

import logging
import time
from pathlib import Path

import yaml

from image_matcher import load_template, capture_region, find_match
from mouse_controller import click_at, move_to_center


class Monitor:
    """Monitors screen for a button image and clicks when found."""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize monitor with configuration.

        Args:
            config_path: Path to the YAML configuration file.
        """
        self.config = self._load_config(config_path)
        self.logger = self._setup_logging()
        self.template = None
        self.running = False

    def _load_config(self, config_path: str) -> dict:
        """Load configuration from YAML file.

        Args:
            config_path: Path to the configuration file.

        Returns:
            Configuration dictionary.

        Raises:
            FileNotFoundError: If config file doesn't exist.
        """
        with open(config_path, "r") as f:
            return yaml.safe_load(f)

    def _setup_logging(self) -> logging.Logger:
        """Configure file and console logging with timestamps.

        Returns:
            Configured logger instance.
        """
        logger = logging.getLogger("VideoPlayMonitor")
        logger.setLevel(logging.INFO)

        # Clear any existing handlers
        logger.handlers.clear()

        # Create formatter
        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # File handler
        log_file = self.config.get("log_file", "clicks.log")
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        return logger

    def run(self) -> None:
        """Main monitoring loop.

        Captures screen region, searches for button, clicks if found.
        Runs indefinitely until interrupted with Ctrl+C.
        """
        # Load template image
        image_path = self.config["image_path"]
        if not Path(image_path).exists():
            self.logger.error(f"Template image not found: {image_path}")
            self.logger.info("Please place your button image in the images/ folder")
            return

        self.template = load_template(image_path)
        self.logger.info("Monitor started")
        self.logger.info(f"Watching for: {image_path}")

        # Get config values
        region = self.config["search_region"]
        check_interval = self.config.get("check_interval", 0.5)
        threshold = self.config.get("match_threshold", 0.8)
        cooldown = self.config.get("click_cooldown", 3.0)

        self.running = True
        last_click_time = 0

        try:
            while self.running:
                current_time = time.time()

                # Check cooldown
                if current_time - last_click_time < cooldown:
                    time.sleep(check_interval)
                    continue

                # Capture screen region
                screenshot = capture_region(
                    region["x"], region["y"],
                    region["width"], region["height"]
                )

                # Search for button
                match = find_match(self.template, screenshot, threshold)

                if match:
                    # Adjust coordinates to screen position
                    match_x = region["x"] + match[0]
                    match_y = region["y"] + match[1]
                    confidence = match[2]

                    self.logger.info(
                        f"Button found at ({match_x}, {match_y}), "
                        f"confidence: {confidence:.2f}"
                    )

                    # Click the button
                    click_at(match_x, match_y)

                    # Move mouse to center
                    center = move_to_center()

                    self.logger.info(
                        f"Clicked at ({match_x}, {match_y}), "
                        f"moved mouse to center ({center[0]}, {center[1]})"
                    )

                    last_click_time = current_time

                time.sleep(check_interval)

        except KeyboardInterrupt:
            self.logger.info("Monitor stopped by user (Ctrl+C)")
        finally:
            self.running = False
            self.logger.info("Monitor shutdown complete")
