# 🛡️ Stealth Outreach Engine: Dual-Core Edition

A high-performance, professional-grade automation suite designed for human-like social media outreach and strategic lead generation. Now available in two powerful versions: **Python (Full Suite)** and **C++ (Native Performance)**.

---

## 🚀 Two Versions, One Goal: Undetectable Outreach

### 🐍 Python Edition (`human_typer.py`)
The feature-rich flagship version with a full GUI suite.
*   **Theme Studio**: Interactive GUI (`theme_manager.py`) to design custom looks in real-time.
*   **Rich Animations**: Advanced Liquid Pulse and Glitch effects.
*   **Cross-Platform Support**: Built on Python/Tkinter.
*   **Best For**: Users who want full visual customization and a graphical theme editor.

### ⚡ C++ Edition (`human_typer.exe`)
The ultra-fast, native Windows version with zero overhead.
*   **Minimalist UI**: Sleek, owner-drawn dark menus (#303030) with native Windows performance.
*   **Dual Triggering**: Show menu on click; no accidental re-opening.
*   **Low Resource Usage**: Pure Win32/GDI+ implementation for maximum stealth.
*   **Feature Parity**: Includes the same AI Variator, Bezier paths, and History systems as the Python version.
*   **Best For**: Power users who need maximum speed, stability, and a minimalist desktop footprint.

---

## 💎 Shared Innovation: The Stealth Core

Regardless of the version you choose, you get our advanced stealth stack:
*   **🖱️ Human-Curve Mouse Control**: Non-linear **Bezier Curve** paths with randomized jitter and human-like "hand flourishes."
*   **🎭 AI Variation Engine**: A 50% chance to locally mutate your messages using synonyms, ensuring no two outreaches are identical.
*   **🕒 Persistent Vault**: Automatically tracks your last 40 outreaches in a "RECENT" menu and saves usage counts to `messages.json`.
*   **📅 Utility Tools**: Built-in human-typer for current date/time and custom clipboards.

---

## 🛠️ Setup & Usage

### 🐍 Running the Python Suite
```bash
# 1. Install dependencies
pip install pyautogui pyperclip pynput tkinter

# 2. Design your look (Optional)
python theme_manager.py

# 3. Launch the engine
python human_typer.py --theme 4
```

### ⚡ Running the C++ Version
```bash
# No dependencies required! Just run the pre-compiled binary:
./human_typer.exe
```
*Note: If you want to recompile, use MinGW:*
`g++ human_typer.cpp -o human_typer.exe -lgdiplus -lgdi32 -luser32 -mwindows -std=c++17`

---

## ⌨️ Controls

| Action | Python Version | C++ Version |
| :--- | :--- | :--- |
| **Open Menu** | Hover over Dot | **Left-Click** Dot |
| **Move Dot** | Left-Click & Drag | Left-Click & Drag |
| **Emergency Stop** | Press `Esc` | Press `Esc` |
| **Theming** | `theme_manager.py` | Edit `themes.json` directly |
| **Positioning** | Draggable anywhere | Draggable anywhere |

---

*Designed for high-speed, professional prospecting.* 🚀
