# Spotify Lyrics Overlay

A desktop synchronized lyrics overlay for Spotify on Linux.

It uses MPRIS to read the current Spotify track and supports multiple synchronized lyric providers.

## Features

- Spotify/MPRIS playback synchronization
- Always-on-top lyrics overlay
- Spicetify-inspired visual themes
- Spotify Green, Spotify Dark, Dracula, Nord, AMOLED, Neon Wave, and more
- Previous and next lyric lines
- Editable overlay position and size
- Tray menu
- KDE global shortcut support
- Optional Hindi-to-Hinglish transliteration
- Multiple lyric backends

## Requirements

- Linux
- Python 3.10 or newer
- Spotify with MPRIS support
- PyQt6
- D-Bus session
- qasync

## Installation

```bash
git clone https://github.com/akshitbhagaf-coder/spotify-lyrics-overlay.git
cd spotify-lyrics-overlay
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python -m spotify_lyrics_overlay
```

## Controls

- Open the tray menu to select a theme.
- Use `Edit Mode` to move or resize the overlay.
- Use `Settings` to change lyric providers, font sizes, and line counts.
- The KDE global shortcut is configured by the application when available.

## License

MIT
