#!/usr/bin/env python3
"""
Auto Video Play Monitor - Single file version for packaging as executable.

Monitors a screen region for a video pause button image. When detected,
automatically clicks the button to resume playback and moves mouse to center.
"""

import argparse
import logging
import sys
import time
from pathlib import Path

import cv2
import mss
import numpy as np
import pyautogui
import yaml


# Disable pyautogui's fail-safe
pyautogui.FAILSAFE = False


# ============================================================================
# Image Matching Functions
# ============================================================================

def load_template(image_path: str) -> np.ndarray:
    """Load button image using OpenCV."""
    template = cv2.imread(image_path)
    if template is None:
        raise ValueError(f"Could not load image: {image_path}")
    return template


def capture_region(x: int, y: int, width: int, height: int) -> np.ndarray:
    """Capture screen region using mss."""
    with mss.mss() as sct:
        monitor = {"top": y, "left": x, "width": width, "height": height}
        screenshot = sct.grab(monitor)
        img = np.array(screenshot)
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)


def find_match(
    template: np.ndarray, screenshot: np.ndarray, threshold: float
) -> tuple | None:
    """Find template in screenshot using template matching."""
    template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
    screenshot_gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)

    result = cv2.matchTemplate(screenshot_gray, template_gray, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

    if max_val >= threshold:
        h, w = template_gray.shape
        center_x = max_loc[0] + w // 2
        center_y = max_loc[1] + h // 2
        return (center_x, center_y, max_val)
    return None


# ============================================================================
# Mouse Control Functions
# ============================================================================

def click_at(x: int, y: int) -> None:
    """Click at the specified coordinates."""
    pyautogui.click(x, y)


def move_to_center() -> tuple[int, int]:
    """Move mouse to the center of the screen."""
    screen_width, screen_height = pyautogui.size()
    center_x = screen_width // 2
    center_y = screen_height // 2
    pyautogui.moveTo(center_x, center_y)
    return (center_x, center_y)


# ============================================================================
# Monitor Class
# ============================================================================

class Monitor:
    """Monitors screen for a button image and clicks when found."""

    DEFAULT_CONFIG = {
        "image_path": "play_button.png",
        "search_region": {"x": 0, "y": 0, "width": 1920, "height": 1080},
        "check_interval": 0.5,
        "match_threshold": 0.8,
        "log_file": "clicks.log",
        "click_cooldown": 3.0,
    }

    def __init__(self, config_path: str = None):
        """Initialize monitor with configuration."""
        self.config = self._load_config(config_path)
        self.logger = self._setup_logging()
        self.template = None
        self.running = False

    def _load_config(self, config_path: str | None) -> dict:
        """Load configuration from YAML file or use defaults."""
        config = self.DEFAULT_CONFIG.copy()

        if config_path and Path(config_path).exists():
            with open(config_path, "r") as f:
                user_config = yaml.safe_load(f)
                if user_config:
                    # Merge user config with defaults
                    for key, value in user_config.items():
                        if key == "search_region" and isinstance(value, dict):
                            config["search_region"].update(value)
                        else:
                            config[key] = value
        return config

    def _setup_logging(self) -> logging.Logger:
        """Configure file and console logging with timestamps."""
        logger = logging.getLogger("VideoPlayMonitor")
        logger.setLevel(logging.INFO)
        logger.handlers.clear()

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
        try:
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.INFO)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except Exception as e:
            logger.warning(f"Could not create log file: {e}")

        return logger

    def run(self) -> None:
        """Main monitoring loop."""
        image_path = self.config["image_path"]

        # Try to find the image in several locations
        possible_paths = [
            image_path,
            Path(sys.executable).parent / image_path,
            Path(__file__).parent / image_path,
            Path.cwd() / image_path,
        ]

        template_path = None
        for path in possible_paths:
            if Path(path).exists():
                template_path = str(path)
                break

        if not template_path:
            self.logger.error(f"Template image not found: {image_path}")
            self.logger.info("Please place your button image in the same folder as the exe")
            self.logger.info("Press Enter to exit...")
            input()
            return

        self.template = load_template(template_path)
        self.logger.info("Monitor started")
        self.logger.info(f"Watching for: {template_path}")

        region = self.config["search_region"]
        check_interval = self.config.get("check_interval", 0.5)
        threshold = self.config.get("match_threshold", 0.8)
        cooldown = self.config.get("click_cooldown", 3.0)

        self.logger.info(f"Search region: {region}")
        self.logger.info(f"Threshold: {threshold}, Interval: {check_interval}s, Cooldown: {cooldown}s")
        self.logger.info("Press Ctrl+C to stop")

        self.running = True
        last_click_time = 0

        try:
            while self.running:
                current_time = time.time()

                if current_time - last_click_time < cooldown:
                    time.sleep(check_interval)
                    continue

                screenshot = capture_region(
                    region["x"], region["y"],
                    region["width"], region["height"]
                )

                match = find_match(self.template, screenshot, threshold)

                if match:
                    match_x = region["x"] + match[0]
                    match_y = region["y"] + match[1]
                    confidence = match[2]

                    self.logger.info(
                        f"Button found at ({match_x}, {match_y}), "
                        f"confidence: {confidence:.2f}"
                    )

                    click_at(match_x, match_y)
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


# ============================================================================
# Main Entry Point
# ============================================================================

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

    print("=" * 60)
    print("  Auto Video Play Monitor")
    print("=" * 60)
    print()

    try:
        monitor = Monitor(config_path=args.config)
        monitor.run()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        print("Press Enter to exit...")
        input()
        sys.exit(1)


if __name__ == "__main__":
    main()
