"""Image matching module using OpenCV template matching."""

import cv2
import numpy as np
import mss


def load_template(image_path: str) -> np.ndarray:
    """Load button image using OpenCV.

    Args:
        image_path: Path to the template image file.

    Returns:
        The loaded image as a numpy array in BGR format.

    Raises:
        FileNotFoundError: If the image file doesn't exist.
        ValueError: If the image cannot be loaded.
    """
    template = cv2.imread(image_path)
    if template is None:
        raise ValueError(f"Could not load image: {image_path}")
    return template


def capture_region(x: int, y: int, width: int, height: int) -> np.ndarray:
    """Capture screen region using mss.

    Args:
        x: Left coordinate of the region.
        y: Top coordinate of the region.
        width: Width of the region.
        height: Height of the region.

    Returns:
        Screenshot as a numpy array in BGR format.
    """
    with mss.mss() as sct:
        monitor = {"top": y, "left": x, "width": width, "height": height}
        screenshot = sct.grab(monitor)
        # Convert from BGRA to BGR
        img = np.array(screenshot)
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)


def find_match(
    template: np.ndarray, screenshot: np.ndarray, threshold: float
) -> tuple[int, int, float] | None:
    """Find template in screenshot using template matching.

    Args:
        template: The template image to search for.
        screenshot: The screenshot to search in.
        threshold: Minimum confidence level (0.0-1.0).

    Returns:
        Tuple of (x, y, confidence) if match found, None otherwise.
        The x, y coordinates are the center of the matched region.
    """
    # Convert both to grayscale for matching
    template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
    screenshot_gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)

    # Perform template matching
    result = cv2.matchTemplate(screenshot_gray, template_gray, cv2.TM_CCOEFF_NORMED)

    # Find the best match
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

    if max_val >= threshold:
        # Calculate center of matched region
        h, w = template_gray.shape
        center_x = max_loc[0] + w // 2
        center_y = max_loc[1] + h // 2
        return (center_x, center_y, max_val)

    return None
