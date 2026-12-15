# YT-DLP Downloader

A simple Windows desktop app that gives [yt-dlp](https://github.com/yt-dlp/yt-dlp) a graphical interface. Paste a link, pick a folder, name the file, and click download.

> **Credit:** I did not create yt-dlp. yt-dlp is an independent open-source project made by its own developers and contributors, and all the downloading work is done by their software. This project is only a small graphical wrapper that runs `yt-dlp.exe` for you. Please support the original project: https://github.com/yt-dlp/yt-dlp

## What's in this repo

| File | What it does |
| --- | --- |
| `yt_dlp_gui.py` | The app itself. A Python (tkinter) program that builds a yt-dlp command from what you type into the window, runs it, and shows the progress and output. |
| `build.bat` | A helper for Windows. Installs PyInstaller and packages `yt_dlp_gui.py` and `yt-dlp.exe` into one standalone app at `dist\YT-DLP Downloader.exe`. |
| `README.md` | This file. |
| `yt-dlp.exe` | **Not included.** Download it yourself from the [official yt-dlp releases](https://github.com/yt-dlp/yt-dlp/releases) and place it next to the files above. |
| `ffmpeg.exe` | **Not included.** Download it from [ffmpeg.org](https://ffmpeg.org/download.html). Used to merge video and audio into an MP4. |

## What each part of the window does

- **Video URL**: the link to the video you want to download.
- **Save to folder / Browse...**: where the finished file is saved. Defaults to your own Downloads folder.
- **File name**: the name for your MP4 (the `.mp4` is added for you). Leave it blank to use the video's title.
- **yt-dlp.exe / Locate...**: the path to `yt-dlp.exe`. Filled in automatically if it's bundled or next to the app. Use Locate if it can't be found.
- **Download**: starts the download. Pressing Enter does the same.
- **Cancel**: stops the download in progress.
- **Open folder**: opens your save folder in File Explorer.
- **Progress bar and status line**: show how far along the download is.
- **Log panel**: shows the exact command that was run and everything yt-dlp prints, including errors and warnings. Check here first if something goes wrong.

## Requirements

- Windows 10 or 11
- [ffmpeg](https://ffmpeg.org/download.html) for merging video and audio into MP4 at the best quality. Put `ffmpeg.exe` next to the app, or add it to your PATH.
- A JavaScript runtime for YouTube: [Deno](https://deno.com) (`winget install DenoLand.Deno`) or Node.js. yt-dlp needs one to download from YouTube.
- To run from source or build the exe: Python 3.8+

## How to use

### Option 1: Run from source

1. Put `yt_dlp_gui.py` and `yt-dlp.exe` in the same folder.
2. Run `python yt_dlp_gui.py`.

### Option 2: Build a standalone exe

1. Put `build.bat`, `yt_dlp_gui.py` and `yt-dlp.exe` in the same folder.
2. Double-click `build.bat`.
3. Your app will be at `dist\YT-DLP Downloader.exe`. `yt-dlp.exe` is bundled inside it.
4. Put `ffmpeg.exe` in the same folder as the finished app.

## Troubleshooting

- **"ffmpeg is not installed" warning:** put `ffmpeg.exe` next to the app, or add its folder to PATH and restart. The log shows which ffmpeg was found.
- **HTTP 403 or "No supported JavaScript runtime":** install Deno or Node.js, and update to the latest `yt-dlp.exe`. YouTube changes often.
- **Download fails on a particular site:** update `yt-dlp.exe`.
- **Antivirus or SmartScreen warning:** this is common for apps built with PyInstaller. Build it yourself from the source here if you want to be sure.

## Legal

This tool does not host or distribute any content. You are responsible for how you use it. Only download content you have the right to download, and follow copyright law and each site's terms of service.

yt-dlp is released under the [Unlicense](https://github.com/yt-dlp/yt-dlp/blob/master/LICENSE). FFmpeg has its own license; see [ffmpeg.org](https://ffmpeg.org/legal.html).

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

This license covers only the code in this repository. yt-dlp and FFmpeg are separate projects with their own licenses.
