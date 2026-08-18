# SubSync Craft 🎬

An automated, cross-platform subtitle downloader and surgical precision synchronizer built with Python.

**SubSync Craft** automatically fetches domestic subtitles (Serbian, Croatian, Bosnian) for your movie or TV show files and perfectly aligns their timing using **ALASS** (Advanced Language-Agnostic Subtitle Synchronizer) against an English reference subtitle. It also automatically detects and fixes character encoding issues (UTF-8 with BOM) to guarantee proper rendering of special characters (`č`, `ć`, `š`, `đ`, `ž`).

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)

---

## ✨ Features

- **Drag & Drop GUI**: Built-in desktop interface supporting single files or entire folder trees.
- **Multi-Source Subtitle Fetching**: Leverages Subliminal to query multiple subtitle providers for SR/HR/BS subtitles.
- **Reference-Based Sub-to-Sub Sync**: Downloads an English reference subtitle and uses `ALASS` for frame-accurate timing synchronization.
- **Auto Encoding Fix**: Automatically converts non-standard encodings to `UTF-8 with BOM` for seamless playback in players like MPC-HC, VLC, and Plex.
- **Clean File Management**: Automatically cleans up temporary reference files upon completion.

---

## 🛠️ Prerequisites & Installation

### 1. External Dependency: ALASS
SubSync Craft relies on [ALASS](https://github.com/kaaki/alass) for timing alignment.

1. Download the latest binary for your system from the [ALASS Releases page](https://github.com/kaaki/alass/releases).
2. Extract the archive and place `alass.exe` (or `alass` on Linux/macOS) into:
   - The same directory as this script, **OR**
   - A folder included in your system's `PATH`.

### 2. Python Dependencies
Clone this repository and install the required packages:

```bash
git clone https://github.com/vlajkoni-dotcom/SubSync-Craft.git
cd SubSync-Craft
pip install -r requirements.txt
```

---

## 🚀 Usage

Launch the application by running:

```bash
python auto_sub_downloader.py
```

1. Drag and drop your video files (`.mp4`, `.mkv`, `.avi`, etc.) or directories into the application window.
2. The application will sequentially search, download, fix encodings, and surgically sync the subtitles.
3. Enjoy your perfectly synced media!

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
