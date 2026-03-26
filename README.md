<div align="center">

# 🚀 Multi App Launcher

**Launch multiple Windows executables in one click — with optional delay and optional browser profile separation (Firefox/Chrome).**

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![GUI](https://img.shields.io/badge/GUI-Tkinter-informational?style=flat)](https://docs.python.org/3/library/tkinter.html)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=flat&logo=windows&logoColor=white)](#)

[Features](#features) • [Installation](#installation) • [Usage](#usage) • [Configuration](#configuration) • [Build](#build-binary)

</div>

---

## What is this?

This is a small desktop GUI that helps you **launch many apps (multiple `.exe`) quickly**.

It supports:

- Launch **all** or only **selected** executables
- Add a **delay** between launches (to reduce CPU/RAM spikes)
- (Optional) **Separate profiles for browsers** so multiple sessions can run independently

---

## Features

- 📦 Add one or many `.exe` files (with validation + file size display)
- 🧭 Launch **All** or **Selected**
- 🕒 Configurable launch delay (default `0.5s`)
- 🌐 Optional browser profile separation:
  - Firefox: `-no-remote -P ProfileN` (you need to create profiles first)
  - Chrome: `--user-data-dir=ProfileN` (creates folders in the working directory)
  - Edge: detected (no special args are applied)
- 💾 Save/load settings to `multi_launcher_config.json`
- 🧾 Built-in execution log with timestamps + “Clear Status” button
- 🪟 Runs windowed (no extra console window on Windows)

---

## Screenshot

![Multi App Launcher](screenshot/Multi_App_Launcher.png)

---

## Installation

### Requirements

| Dependency | Version | Notes |
|:-----------|:--------|:------|
| Python | 3.9+ | Required |
| Tkinter | bundled | Included with most Python installs on Windows |

### From source

```powershell
python .\firefox_launcher.py
```

---

## Usage

| Action | How |
|:-------|:----|
| Add an executable | Click **Add Executable** |
| Add multiple | Click **Add Multiple** |
| Remove | Select rows → **Remove Selected** |
| Clear all | Click **Clear All** |
| Launch everything | Click **Launch All Executables** |
| Launch selected | Select rows → **Launch Selected** |
| Change delay | Adjust **Launch Delay (seconds)** |
| Separate browser profiles | Toggle **Use separate profiles (for browsers)** |
| Save config | Click **Save Configuration** |

---

## Configuration

The app saves to `multi_launcher_config.json` in the **working directory** (next to where you run the script or `.exe`).

Keys:

| Key | Type | Example |
|:----|:-----|:--------|
| `executable_paths` | list | `["C:\\Program Files\\Mozilla Firefox\\firefox.exe"]` |
| `launch_delay` | string | `"0.5"` |
| `use_separate_profiles` | bool | `true` |

Notes:

- On startup, saved paths are loaded only if they still exist on disk.
- Profile numbers are assigned by the current launch order (`Profile1` for the first launched item, etc.).
- When using Chrome profile separation, the app creates `Profile1/`, `Profile2/`, … in the working directory (already ignored in `.gitignore`).
- `multi_launcher_config.json` contains local file paths and is ignored in `.gitignore` by default.

---

## Build Binary

Build a standalone `.exe` using PyInstaller:

```powershell
pip install pyinstaller
pyinstaller "Firefox Multi-Launcher.spec"
```

Output will be in `dist/`.

---

## Project Structure

```text
.
├── firefox_launcher.py            # Tkinter GUI app (entry point)
├── Firefox Multi-Launcher.spec    # PyInstaller build spec
└── screenshot/
    └── Multi_App_Launcher.png
```
