# Auto Video Play Monitor

A Windows executable that monitors your screen for a video pause button and automatically clicks it to resume playback.

## Quick Start (Using Pre-built Executable)

1. Download `AutoVideoMonitor.exe`
2. Take a screenshot of your video player's pause/play button and save it as `play_button.png`
3. Place both files in the same folder
4. Run `AutoVideoMonitor.exe`
5. Press `Ctrl+C` to stop

## Building the Executable

### Requirements
- Windows 10/11
- Python 3.9 or higher

### Build Steps

1. Open Command Prompt in this folder
2. Run the build script:
   ```
   build.bat
   ```
3. Find the executable at `dist\AutoVideoMonitor.exe`

### Manual Build (if build.bat fails)

```cmd
pip install pyinstaller opencv-python pyautogui pyyaml mss
pyinstaller --clean auto_video_monitor.spec
```

## Configuration

Create a `config.yaml` file in the same folder as the executable (optional):

```yaml
image_path: "play_button.png"
search_region:
  x: 0
  y: 0
  width: 1920
  height: 1080
check_interval: 0.5      # seconds between checks
match_threshold: 0.8     # 0.0-1.0 confidence level
log_file: "clicks.log"
click_cooldown: 3.0      # seconds after click before checking again
```

### Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| `image_path` | `play_button.png` | Path to button image |
| `search_region.x` | `0` | Left edge of search area |
| `search_region.y` | `0` | Top edge of search area |
| `search_region.width` | `1920` | Width of search area |
| `search_region.height` | `1080` | Height of search area |
| `check_interval` | `0.5` | Seconds between screen checks |
| `match_threshold` | `0.8` | Match confidence (0.0-1.0) |
| `log_file` | `clicks.log` | Log file path |
| `click_cooldown` | `3.0` | Seconds to wait after clicking |

## Tips

- **Creating the button image**: Pause your video, take a screenshot of JUST the play button (crop tightly), save as PNG
- **Adjust threshold**: Lower (0.6-0.7) if button isn't detected, higher (0.85-0.95) if false positives
- **Limit search region**: Set region to just the video player area for faster detection
- **Logs**: Check `clicks.log` to see when clicks happened

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Button not detected | Lower `match_threshold` to 0.7 or 0.6 |
| False clicks | Raise `match_threshold` to 0.85 or 0.9 |
| Slow detection | Reduce `search_region` size |
| Exe won't start | Run as Administrator |
