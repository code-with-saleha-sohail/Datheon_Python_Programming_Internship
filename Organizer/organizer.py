import logging
import os
import shutil
from pathlib import Path


# File extensions and their respective categories.
EXTENSION_CATEGORIES = {
    # Documents
    ".pdf": "Documents",
    ".doc": "Documents",
    ".docx": "Documents",
    ".txt": "Documents",
    ".rtf": "Documents",
    ".odt": "Documents",
    ".xls": "Documents",
    ".xlsx": "Documents",
    ".csv": "Documents",
    ".ppt": "Documents",
    ".pptx": "Documents",
    ".md": "Documents",

    # Images
    ".jpg": "Images",
    ".jpeg": "Images",
    ".png": "Images",
    ".gif": "Images",
    ".bmp": "Images",
    ".tif": "Images",
    ".tiff": "Images",
    ".webp": "Images",
    ".svg": "Images",
    ".ico": "Images",

    # Videos
    ".mp4": "Videos",
    ".mkv": "Videos",
    ".mov": "Videos",
    ".avi": "Videos",
    ".wmv": "Videos",
    ".flv": "Videos",
    ".webm": "Videos",
    ".m4v": "Videos",

    # Archives
    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",
    ".bz2": "Archives",
    ".xz": "Archives",
    ".tgz": "Archives",

    # Code files
    ".py": "Code",
    ".pyw": "Code",
    ".java": "Code",
    ".c": "Code",
    ".h": "Code",
    ".cpp": "Code",
    ".hpp": "Code",
    ".cs": "Code",
    ".js": "Code",
    ".jsx": "Code",
    ".ts": "Code",
    ".tsx": "Code",
    ".html": "Code",
    ".css": "Code",
    ".php": "Code",
    ".sql": "Code",
    ".json": "Code",
    ".xml": "Code",
    ".yaml": "Code",
    ".yml": "Code",
    ".sh": "Code",
    ".bat": "Code",
    ".ps1": "Code",
    ".ipynb": "Code",
    ".toml": "Code",
    ".ini": "Code",
}

# Handle compound archive extensions.
COMPOUND_ARCHIVE_EXTENSIONS = (
    ".tar.gz",
    ".tar.bz2",
    ".tar.xz"
)


# Configure logging.
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


def get_category(file_path):
    """Return the category folder based on the file extension."""

    filename = file_path.name.lower()

    for extension in COMPOUND_ARCHIVE_EXTENSIONS:
        if filename.endswith(extension):
            return "Archives"

    return EXTENSION_CATEGORIES.get(
        file_path.suffix.lower(),
        "Others"
    )


def get_unique_destination(destination_folder, filename):
    """Generate a unique filename to avoid overwriting existing files."""

    file_path = Path(filename)
    suffix = "".join(file_path.suffixes)

    if suffix:
        base_name = file_path.name[:-len(suffix)]
    else:
        base_name = file_path.name

    destination = destination_folder / file_path.name
    counter = 1

    while os.path.lexists(destination):
        new_name = f"{base_name}_{counter}{suffix}"
        destination = destination_folder / new_name
        counter += 1

    return destination


def move_file_safely(source_file, destination_folder):
    """Move a file without intentionally overwriting another file."""

    for _ in range(1000):

        destination_file = get_unique_destination(
            destination_folder,
            source_file.name
        )

        try:
            shutil.move(
                str(source_file),
                str(destination_file)
            )

            return destination_file

        except FileExistsError:
            continue

    raise FileExistsError(
        f"Could not find an unused name for {source_file.name}"
    )


def organize_directory(directory):
    """Organize files into category folders."""

    stats = {
        "files_found": 0,
        "moved": 0,
        "skipped": 0,
        "errors": 0
    }

    try:
        with os.scandir(directory) as entries:
            entry_list = list(entries)

    except PermissionError as error:
        logging.error(
            "Permission denied while reading %s: %s",
            directory,
            error
        )
        stats["errors"] += 1
        return stats

    except OSError as error:
        logging.error(
            "Could not read directory %s: %s",
            directory,
            error
        )
        stats["errors"] += 1
        return stats

    for entry in entry_list:

        try:
            # Process regular files only.
            if not entry.is_file(follow_symlinks=False):
                stats["skipped"] += 1
                continue

            stats["files_found"] += 1

            source_file = Path(entry.path)

            # Identify the appropriate category.
            category = get_category(source_file)

            destination_folder = directory / category

            try:
                # Create the category folder if it does not exist.
                destination_folder.mkdir(exist_ok=True)

                # Move the file safely.
                destination_file = move_file_safely(
                    source_file,
                    destination_folder
                )

                stats["moved"] += 1

                logging.info(
                    "Moved: %s -> %s",
                    source_file.name,
                    destination_file.relative_to(directory)
                )

            except PermissionError as error:
                stats["errors"] += 1

                logging.error(
                    "Permission denied for %s: %s",
                    source_file.name,
                    error
                )

            except FileNotFoundError as error:
                stats["skipped"] += 1

                logging.warning(
                    "File no longer exists; skipped %s: %s",
                    source_file.name,
                    error
                )

            except FileExistsError as error:
                stats["errors"] += 1

                logging.error(
                    "Name collision for %s: %s",
                    source_file.name,
                    error
                )

            except shutil.Error as error:
                stats["errors"] += 1

                logging.error(
                    "Could not move %s: %s",
                    source_file.name,
                    error
                )

            except OSError as error:
                stats["errors"] += 1

                logging.error(
                    "Could not move %s: %s",
                    source_file.name,
                    error
                )

        except OSError as error:
            stats["errors"] += 1

            logging.error(
                "Could not inspect an item: %s",
                error
            )

    return stats


def main():
    """Start the file organizer and display the execution summary."""

    default_directory = Path.home() / "Downloads"

    print("=" * 55)
    print("             DOWNLOADS / FOLDER ORGANIZER")
    print("=" * 55)

    print("This tool sorts files into Documents, Images, Videos,")
    print("Archives, Code, and Others folders.\n")

    print("Only files directly inside the selected folder are moved.")
    print("Existing subfolders are left unchanged.\n")

    try:
        folder_input = input(
            f"Enter folder path (press Enter for {default_directory}): "
        ).strip()

    except (EOFError, KeyboardInterrupt):
        print("\nOperation cancelled.")
        return

    # Remove quotes from copied Windows paths.
    folder_input = folder_input.strip('"').strip("'")

    target_directory = (
        Path(folder_input).expanduser()
        if folder_input
        else default_directory
    )

    try:
        target_directory = target_directory.resolve()

    except OSError as error:
        logging.error("Invalid folder path: %s", error)
        return

    if not target_directory.exists():
        logging.error(
            "The folder does not exist: %s",
            target_directory
        )
        return

    if not target_directory.is_dir():
        logging.error(
            "The selected path is not a folder: %s",
            target_directory
        )
        return

    print(f"\nSelected folder: {target_directory}")

    try:
        confirmation = input(
            "Move and organize its files? (y/n): "
        ).strip().lower()

    except (EOFError, KeyboardInterrupt):
        print("\nOperation cancelled.")
        return

    if confirmation not in {"y", "yes"}:
        print("\nNo files were moved. Operation cancelled.")
        return

    print("\nOrganizing files...\n")

    stats = organize_directory(target_directory)

    # Display execution summary.
    print("\n" + "=" * 45)
    print("             ORGANIZATION SUMMARY")
    print("=" * 45)

    print(f"Files found:     {stats['files_found']}")
    print(f"Files moved:     {stats['moved']}")
    print(f"Files skipped:   {stats['skipped']}")
    print(f"Errors:          {stats['errors']}")

    print("=" * 45)

    if stats["errors"] == 0:
        print("Organization completed successfully!")
    else:
        print("Organization finished with some errors.")
        print("Check the messages above.")


if __name__ == "__main__":
    main()
