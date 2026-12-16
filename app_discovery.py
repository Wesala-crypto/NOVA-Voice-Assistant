
"""
NOVA Dynamic Application Discovery

Discovers Windows applications through:
1. Start Menu shortcuts
2. Executables available through PATH
3. Dynamic application name matching
"""

import os
import subprocess
import re


def normalize_name(name):
    """Normalize application names for easier matching."""
    return re.sub(r"[^a-z0-9]", "", name.lower())


def discover_applications():
    """Discover applications available to the current Windows user."""

    applications = {}

    start_menu_locations = [
        os.path.join(
            os.environ.get("PROGRAMDATA", ""),
            "Microsoft", "Windows", "Start Menu", "Programs"
        ),
        os.path.join(
            os.environ.get("APPDATA", ""),
            "Microsoft", "Windows", "Start Menu", "Programs"
        )
    ]

    # Discover Start Menu shortcuts
    for folder in start_menu_locations:

        if not os.path.isdir(folder):
            continue

        for root, _, files in os.walk(folder):

            for filename in files:

                if filename.lower().endswith(".lnk"):
                    app_name = os.path.splitext(filename)[0]

                    applications[normalize_name(app_name)] = {
                        "name": app_name,
                        "path": os.path.join(root, filename)
                    }

    # Discover executable applications through PATH
    windows_dir = os.path.normcase(
        os.path.abspath(os.environ.get("WINDIR", r"C:\Windows"))
    )

    for folder in os.environ.get("PATH", "").split(os.pathsep):

        folder = folder.strip('"')

        if not os.path.isdir(folder):
            continue

        normalized_folder = os.path.normcase(
            os.path.abspath(folder)
        )

        try:
            if os.path.commonpath(
                [windows_dir, normalized_folder]
            ) == windows_dir:
                continue
        except ValueError:
            pass

        try:
            for filename in os.listdir(folder):

                if filename.lower().endswith(".exe"):
                    app_name = os.path.splitext(filename)[0]

                    applications.setdefault(
                        normalize_name(app_name),
                        {
                            "name": app_name,
                            "path": os.path.join(folder, filename)
                        }
                    )

        except (PermissionError, OSError):
            continue

    return applications


def find_application(query):
    """Find an installed application using its discovered name."""

    query = normalize_name(query)

    if not query:
        return None

    applications = discover_applications()

    # Exact match
    if query in applications:
        return applications[query]

    # Partial name matching
    matches = [
        app for key, app in applications.items()
        if query in key
    ]

    if len(matches) == 1:
        return matches[0]

    if len(matches) > 1:
        return {
            "ambiguous": True,
            "matches": matches
        }

    return None


def launch_discovered_app(app_path):
    """Launch a discovered Windows application."""

    try:
        if app_path.lower().endswith(".lnk"):
            os.startfile(app_path)
        else:
            subprocess.Popen([app_path])

        return True

    except (OSError, PermissionError):
        return False
