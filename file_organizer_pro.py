#!/usr/bin/env python3
"""
File Organizer Pro - 文件整理专家
Automatically organize files in a directory by their extensions and types.
"""

import os
import shutil
import argparse
import json
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed


# Default category mappings
DEFAULT_CATEGORIES = {
    "Documents": [
        ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
        ".txt", ".md", ".csv", ".odt", ".ods", ".odp", ".rtf",
    ],
    "Images": [
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp",
        ".ico", ".tiff", ".tif", ".raw", ".heic",
    ],
    "Videos": [
        ".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm",
        ".m4v", ".mpeg", ".mpg",
    ],
    "Audio": [
        ".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a",
        ".opus",
    ],
    "Archives": [
        ".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz",
        ".iso",
    ],
    "Code": [
        ".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c",
        ".h", ".hpp", ".go", ".rs", ".swift", ".kt", ".rb", ".php",
        ".sh", ".bat", ".ps1", ".sql", ".yaml", ".yml", ".toml",
        ".json", ".xml",
    ],
    "Applications": [
        ".exe", ".msi", ".dmg", ".app", ".deb", ".rpm", ".apk",
    ],
}


class FileOrganizer:
    """Organize files in a directory by category."""

    def __init__(self, base_dir: str, categories: dict = None, dry_run: bool = False):
        self.base_dir = Path(base_dir).resolve()
        if not self.base_dir.exists():
            raise FileNotFoundError(f"Directory not found: {base_dir}")
        self.categories = categories or DEFAULT_CATEGORIES
        self.dry_run = dry_run
        self.stats = {"moved": 0, "skipped": 0, "errors": 0, "by_category": {}}

    def get_category(self, ext: str) -> str:
        """Determine the category for a given file extension."""
        ext = ext.lower()
        for category, extensions in self.categories.items():
            if ext in extensions:
                return category
        return "Others"

    def organize(self, recursive: bool = False, simulate: bool = False) -> dict:
        """
        Organize all files in the base directory into category folders.
        
        Args:
            recursive: Whether to scan subdirectories recursively
            simulate: If True, only show what would be done without moving
        
        Returns:
            Statistics dict with move counts and errors
        """
        if simulate:
            self.dry_run = True

        pattern = "**/*" if recursive else "*"
        files = [f for f in self.base_dir.glob(pattern) if f.is_file()]

        # Skip files in already-organized category folders
        category_folders = set(self.categories.keys()) | {"Others"}
        files = [f for f in files if f.parent.name not in category_folders]

        if not files:
            print("No files to organize.")
            return self.stats

        print(f"Found {len(files)} files to organize...")

        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = {executor.submit(self._move_file, f): f for f in files}
            for future in as_completed(futures):
                f = futures[future]
                try:
                    result = future.result()
                    if result:
                        category, status = result
                        self.stats["by_category"][category] = \
                            self.stats["by_category"].get(category, 0) + 1
                        if status == "moved":
                            self.stats["moved"] += 1
                        else:
                            self.stats["skipped"] += 1
                except Exception as e:
                    self.stats["errors"] += 1
                    print(f"  Error processing {f.name}: {e}")

        self._print_summary()
        return self.stats

    def _move_file(self, file_path: Path):
        """Move a single file to its category folder."""
        ext = file_path.suffix
        category = self.get_category(ext)
        target_dir = self.base_dir / category
        target_path = target_dir / file_path.name

        # Handle filename conflicts
        if target_path.exists():
            stem = file_path.stem
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            target_path = target_dir / f"{stem}_{ts}{ext}"

        if self.dry_run:
            print(f"  [DRY RUN] Would move: {file_path.name} -> {category}/")
            return category, "simulated"

        target_dir.mkdir(exist_ok=True)
        shutil.move(str(file_path), str(target_path))
        print(f"  Moved: {file_path.name} -> {category}/")
        return category, "moved"

    def _print_summary(self):
        """Print organization summary."""
        print("\n" + "=" * 50)
        print("ORGANIZATION SUMMARY")
        print("=" * 50)
        print(f"  Total moved:  {self.stats['moved']}")
        print(f"  Total skipped: {self.stats['skipped']}")
        print(f"  Errors:        {self.stats['errors']}")
        if self.stats["by_category"]:
            print("\n  By category:")
            for cat in sorted(self.stats["by_category"]):
                print(f"    {cat}: {self.stats['by_category'][cat]} files")
        print("=" * 50)

    def reverse(self):
        """Move all files back from category folders to the base directory."""
        for category in list(self.categories.keys()) + ["Others"]:
            cat_dir = self.base_dir / category
            if not cat_dir.exists():
                continue
            for file_path in cat_dir.iterdir():
                if file_path.is_file():
                    dest = self.base_dir / file_path.name
                    if dest.exists():
                        stem = file_path.stem
                        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                        dest = self.base_dir / f"{stem}_{ts}{file_path.suffix}"
                    shutil.move(str(file_path), str(dest))
                    print(f"  Restored: {category}/{file_path.name}")
        print("\nReverse complete! All files restored to base directory.")


def load_custom_config(config_path: str) -> dict:
    """Load custom category configuration from a JSON file."""
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(
        description="File Organizer Pro - Automatically organize files by type",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                    Organize current directory
  %(prog)s -d ~/Downloads     Organize Downloads folder
  %(prog)s -d . -r            Organize recursively
  %(prog)s -d . --simulate    Preview changes without moving
  %(prog)s --reverse          Undo organization
  %(prog)s -c config.json     Use custom category config
        """,
    )
    parser.add_argument("-d", "--directory", default=".",
                        help="Directory to organize (default: current)")
    parser.add_argument("-r", "--recursive", action="store_true",
                        help="Scan subdirectories recursively")
    parser.add_argument("--simulate", action="store_true",
                        help="Preview changes without moving files")
    parser.add_argument("--reverse", action="store_true",
                        help="Move all files back from category folders")
    parser.add_argument("-c", "--config", type=str,
                        help="Path to custom category JSON config")
    parser.add_argument("--version", action="store_true",
                        help="Show version information")

    args = parser.parse_args()

    if args.version:
        print("File Organizer Pro v1.0.0")
        return

    categories = None
    if args.config:
        categories = load_custom_config(args.config)

    organizer = FileOrganizer(
        base_dir=args.directory,
        categories=categories,
    )

    if args.reverse:
        organizer.reverse()
    else:
        organizer.organize(recursive=args.recursive, simulate=args.simulate)


if __name__ == "__main__":
    main()
