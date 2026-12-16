
"""
NOVA Application Launcher

Windows is the current development adapter.
The architecture allows Android support in the future.
"""

import os
import subprocess
import shutil


# Approved applications NOVA can launch
WINDOWS_APPS = {
    "chrome": [
        "chrome",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ],
    "google chrome": [
        "chrome",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ],
    "vscode": ["code"],
    "vs code": ["code"],
    "visual studio code": ["code"],
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
}


def normalize_app_name(app_name):
    """Standardise an application name."""
    return app_name.strip().lower()


def launch_app(app_name):
    """Launch an approved Windows application."""

    app_name = normalize_app_name(app_name)

    if not app_name:
        return {
            "success": False,
            "message": "No application name provided."
        }

    command = WINDOWS_APPS.get(app_name)

    if not command:
        return {
            "success": False,
            "app": app_name,
            "message": "This application is not on NOVA's approved list."
        }

    try:
        # Resolve executable using Windows PATH or known installation paths
        executable = None

        for candidate in command:
            if os.path.isabs(candidate):
                if os.path.isfile(candidate):
                    executable = candidate
                    break
            else:
                executable = shutil.which(candidate)
                if executable:
                    break

        if not executable:
            return {
                "success": False,
                "app": app_name,
                "message": "Application is not installed or could not be found."
            }

        subprocess.Popen([executable])

        return {
            "success": True,
            "platform": "windows",
            "app": app_name,
            "message": f"Opening {app_name}."
        }

    except OSError:
        return {
            "success": False,
            "app": app_name,
            "message": "NOVA could not launch this application."
        }
