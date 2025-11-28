# OSRS Wiki Desktop App

A lightweight desktop application for browsing the [Old School RuneScape Wiki](https://oldschool.runescape.wiki/) without the high memory usage of Chromium-based browsers. Built with Python and `pywebview`, which uses native webview components (WebView2 on Windows, WebKit on macOS/Linux).

## Features

- **Lightweight**: Uses native webview components instead of Chromium, resulting in significantly lower memory usage
- **Built-in Ad Blocker**: Automatically blocks ads and tracking scripts
- **Native Performance**: Leverages your system's native webview for optimal performance
- **Cross-platform**: Works on Windows, macOS, and Linux

## Requirements

- Python 3.7 or higher
- Windows 10/11 (with WebView2), macOS 10.14+, or Linux (with WebKitGTK)

## Installation

1. Clone or download this repository

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

### Windows
- WebView2 is usually pre-installed on Windows 10/11. If not, it will be automatically downloaded on first run.

### macOS
- WebKit is included with macOS.

### Linux
- Install WebKitGTK:
  - **Ubuntu/Debian**: `sudo apt-get install python3-webkit`
  - **Fedora**: `sudo dnf install webkitgtk3`
  - **Arch**: `sudo pacman -S webkit2gtk`

## Usage

Run the application:
```bash
python main.py
```

The app will open with the OSRS Wiki homepage. The ad blocker runs automatically in the background.

## How It Works

- **pywebview**: Uses native webview components instead of bundling Chromium, resulting in much lower memory footprint
- **Ad Blocking**: 
  - Blocks known ad domains and tracking scripts
  - Removes ad elements from the DOM using JavaScript injection
  - Monitors for dynamically loaded ads

## Memory Usage

Compared to Chromium-based browsers (Chrome, Edge, Electron apps), this app uses significantly less memory because it leverages your system's native webview instead of bundling an entire browser engine.

## Troubleshooting

- **App won't start**: Make sure you have the required webview runtime installed for your platform
- **Ads still showing**: The ad blocker uses conservative filtering to avoid breaking website functionality. Some ads may still appear if they're served from the same domain as the wiki
- **Page not loading**: Check your internet connection and ensure the wiki is accessible

## License

This project is provided as-is for personal use.

## Credits

- Built with [pywebview](https://github.com/r0x0r/pywebview)
- Wiki content from [Old School RuneScape Wiki](https://oldschool.runescape.wiki/)

