
import re

# Applications currently supported by NOVA
APP_CATALOG = {
    "Chrome": [
        "chrome",
        "google chrome",
        "my browser",
        "browser"
    ],

    "Visual Studio Code": [
        "visual studio code",
        "vs code",
        "vscode",
        "code editor"
    ],

    "Notepad": [
        "notepad"
    ],

    "Calculator": [
        "calculator",
        "calc"
    ]
}


def extract_app_name(command):
    command = command.lower().strip()

    for app_name, aliases in APP_CATALOG.items():
        for alias in sorted(aliases, key=len, reverse=True):
            pattern = r"\b" + re.escape(alias) + r"\b"

            if re.search(pattern, command):
                return app_name

    return None
