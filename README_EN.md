# File Organizer Pro

A lightweight Python tool that automatically organizes files into categorized folders by type.

## Features

- **Auto-classify** — Sorts files into 7 categories: Documents, Images, Videos, Audio, Archives, Code, Applications
- **Dry-run mode** — Preview changes before actually moving files
- **One-click restore** — Reverts all changes back to original layout
- **Custom rules** — Define your own file type mappings via JSON config
- **Fast** — Multi-threading support for large directories
- **Cross-platform** — Works on Windows, macOS, and Linux

## Quick Start

`ash
# Organize current directory
python file_organizer_pro.py

# Organize a specific folder (preview only)
python file_organizer_pro.py /path/to/folder --dry-run

# Organize with custom rules
python file_organizer_pro.py /path/to/folder --config my_rules.json

# Restore last organization
python file_organizer_pro.py /path/to/folder --restore
`

## Categories

| Category | Common File Types |
|----------|-----------------|
| Documents | PDF, Word, Excel, PPT, TXT, MD, CSV |
| Images | JPG, PNG, GIF, SVG, WEBP, BMP |
| Videos | MP4, AVI, MKV, MOV, WMV, FLV |
| Audio | MP3, WAV, FLAC, AAC, OGG |
| Archives | ZIP, RAR, 7Z, TAR, GZ |
| Code | Python, JS, HTML, CSS, Java, C++ |
| Applications | EXE, MSI, DMG, APK, DEB |

## Requirements

- Python 3.6+

No third-party dependencies required.

## License

MIT
