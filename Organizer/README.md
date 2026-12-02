Smart File Organizer

A Python-based desktop automation utility designed to organize cluttered directories, such as the Downloads folder, by automatically sorting files into category-based subfolders according to their extensions.

The program scans the selected directory using `os.scandir()` and uses an extension-mapping system to identify file types. It dynamically creates folders and safely moves files using `shutil.move()`, while handling duplicate filenames, permission errors, and other file-related exceptions.

Key Features:
- Automatic file detection and categorization.
- Dynamic creation of category folders.
- Organizes Documents, Images, Videos, Archives, Code, and Others.
- Safe file movement using Python's `shutil` module.
- Prevents accidental overwriting through unique filename generation.
- Handles permission errors and file-access exceptions.
- Displays a formatted execution summary.
- Allows users to select a directory before organizing files.

Technologies: Python, OS Module, Shutil, Pathlib, File Handling, Exception Handling, and Logging.
