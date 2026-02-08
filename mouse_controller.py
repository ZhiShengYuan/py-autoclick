"""Mouse control module using pyautogui."""

import pyautogui


# Disable pyautogui's fail-safe (moving mouse to corner stops program)
# We handle Ctrl+C gracefully instead
pyautogui.FAILSAFE = False


def click_at(x: int, y: int) -> None:
    """Click at the specified coordinates.

    Args:
        x: X coordinate to click.
        y: Y coordinate to click.
    """
    pyautogui.click(x, y)


def move_to_center() -> tuple[int, int]:
    """Move mouse to the center of the screen.

    Returns:
        Tuple of (center_x, center_y) coordinates.
    """
    screen_width, screen_height = pyautogui.size()
    center_x = screen_width // 2
    center_y = screen_height // 2
    pyautogui.moveTo(center_x, center_y)
    return (center_x, center_y)
