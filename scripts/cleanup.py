import argparse
import shutil
from pathlib import Path

BASE_CATEGORIES = {
    "PDFs": [".pdf"],
    "Text": [".txt", ".docx"],
    "Spreadsheets": [".xlsx", ".csv"],
    "Archives": [".zip", ".tar", ".tar.gz"],
    "Applications": [".exe"],
}

DOWNLOADS_CATEGORIES = {
    **BASE_CATEGORIES,
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".avif"],
    "Videos": [".mp4", ".mkv"],
    "Audio": [".mp3"],
    "Applications": [".msi", ".exe"],
    "Disc Files": [".iso"],
    "Scripts": [".ps1", ".bat"],
}

TARGETS = {
    "downloads": (Path.home() / "Downloads", DOWNLOADS_CATEGORIES),
    "documents": (Path.home() / "Documents", BASE_CATEGORIES),
}


def get_unique_destination(dest_folder: Path, filename: str) -> Path:
    """Return a non-colliding destination path inside dest_folder."""
    dest_path = dest_folder / filename
    if not dest_path.exists():
        return dest_path

    if filename.lower().endswith(".tar.gz"):
        stem = filename[:-7]
        suffix = filename[-7:]
    else:
        stem = dest_path.stem
        suffix = dest_path.suffix

    counter = 1
    while True:
        candidate = dest_folder / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def organize(target_dir: Path, categories: dict[str, list[str]], dry_run: bool = False) -> int:
    """Sort files in target_dir into category subfolders and return the moved count."""
    if not target_dir.is_dir():
        print(f"Folder not found: {target_dir}")
        return 0

    moved_count = 0
    for item in target_dir.iterdir():
        if not item.is_file():
            continue

        name_lower = item.name.lower()
        for folder_name, extensions in categories.items():
            if any(name_lower.endswith(ext.lower()) for ext in extensions):
                dest_folder = target_dir / folder_name
                dest_path = get_unique_destination(dest_folder, item.name)
                if dry_run:
                    print(f"[DRY RUN] Would move: {item.name} -> {folder_name}/{dest_path.name}")
                    moved_count += 1
                    break

                try:
                    dest_folder.mkdir(exist_ok=True)
                    if dest_path.name != item.name:
                        print(f"Name collision: saving {item.name} as {dest_path.name}")
                    shutil.move(str(item), str(dest_path))
                    print(f"Moved: {item.name} -> {folder_name}/{dest_path.name}")
                    moved_count += 1
                except OSError as e:
                    print(f"Skipped {item.name}: {e}")
                break

    action = "Would move" if dry_run else "Moved"
    print(f"{action} {moved_count} file(s) into their target folders.")
    return moved_count


def main() -> None:
    parser = argparse.ArgumentParser(description="Organize files into category subfolders.")
    parser.add_argument("--target", choices=TARGETS.keys(), required=True, help="Folder to organize")
    parser.add_argument("--dry-run", action="store_true", help="Preview moves without changing files")
    args = parser.parse_args()

    target_dir, categories = TARGETS[args.target]
    organize(target_dir, categories, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
