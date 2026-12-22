"""Sort files in a directory into subfolders by extension or category."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil


EXTENSION_CATEGORIES: dict[str, set[str]] = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico", ".heic"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt", ".tex"},
    "Spreadsheets": {".csv", ".xlsx", ".xls", ".ods", ".tsv"},
    "Presentations": {".ppt", ".pptx", ".odp", ".key"},
    "Code": {
        ".py", ".js", ".ts", ".jsx", ".tsx", ".html", ".css", ".scss",
        ".json", ".yaml", ".yml", ".toml", ".xml", ".sql", ".sh", ".ps1",
        ".java", ".go", ".rs", ".c", ".cpp", ".h",
    },
    "Archives": {".zip", ".tar", ".gz", ".bz2", ".7z", ".rar", ".xz"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"},
    "Video": {".mp4", ".mkv", ".mov", ".avi", ".webm", ".wmv"},
    "Executables": {".exe", ".msi", ".dmg", ".appimage", ".deb", ".rpm"},
}


def resolve_destination_folder(file_path: Path, by_extension: bool) -> str:
    """Determine the target subfolder name for a given file."""
    ext = file_path.suffix.lower()
    if by_extension:
        return ext.lstrip(".") if ext else "no_extension"

    for category, extensions in EXTENSION_CATEGORIES.items():
        if ext in extensions:
            return category
    return "Other"


def get_unique_target(target_path: Path) -> Path:
    """Avoid overwriting existing files by appending _1, _2, etc. if needed."""
    if not target_path.exists():
        return target_path

    stem = target_path.stem
    suffix = target_path.suffix
    parent = target_path.parent
    counter = 1
    while True:
        candidate = parent / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def organise_directory(
    target_dir: Path,
    *,
    by_extension: bool = False,
    dry_run: bool = False,
    include_hidden: bool = False,
) -> list[tuple[Path, Path]]:
    """Sort top-level files in target_dir into folders and return (src, dst) moves."""
    if not target_dir.is_dir():
        raise NotADirectoryError(f"Target is not a directory: {target_dir}")

    moves: list[tuple[Path, Path]] = []
    for item in sorted(target_dir.iterdir()):
        if not item.is_file():
            continue
        if not include_hidden and item.name.startswith("."):
            continue

        folder_name = resolve_destination_folder(item, by_extension=by_extension)
        dest_dir = target_dir / folder_name
        dest_path = get_unique_target(dest_dir / item.name)

        if not dry_run:
            dest_dir.mkdir(exist_ok=True)
            shutil.move(str(item), str(dest_path))

        moves.append((item, dest_path))

    return moves


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organise files in a folder into subfolders by extension."
    )
    parser.add_argument(
        "directory",
        type=Path,
        help="Path to the directory whose files should be organised",
    )
    parser.add_argument(
        "--by-extension",
        action="store_true",
        help="Sort into folders named after each raw extension (e.g., pdf, jpg) instead of categories",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned moves without modifying any files",
    )
    parser.add_argument(
        "--include-hidden",
        action="store_true",
        help="Also move dotfiles (files starting with '.')",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    moves = organise_directory(
        args.directory,
        by_extension=args.by_extension,
        dry_run=args.dry_run,
        include_hidden=args.include_hidden,
    )

    if not moves:
        print("No files to organise.")
        return 0

    prefix = "[DRY RUN] " if args.dry_run else ""
    for src, dst in moves:
        print(f"{prefix}{src.name} -> {dst.parent.name}/{dst.name}")

    print(f"\n{prefix}Processed {len(moves)} file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
