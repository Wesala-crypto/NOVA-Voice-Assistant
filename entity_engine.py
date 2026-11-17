import re

# Known applications and their alternative names
APP_CATALOG = {
    "Chrome": [
        "chrome",
        "google chrome"
    ],

    "WhatsApp": [
        "whatsapp",
        "whats app"
    ],

    "Microsoft Edge": [
        "edge",
        "microsoft edge",
        "ms edge"
    ],

    "Firefox": [
        "firefox",
        "mozilla firefox"
    ],

    "YouTube": [
        "youtube",
        "you tube"
    ]
}


def extract_app_name(command):

    command = command.lower()

    # Check known application names
    for app_name, aliases in APP_CATALOG.items():

        for alias in sorted(aliases, key=len, reverse=True):

            pattern = r"\b" + re.escape(alias) + r"\b"

            if re.search(pattern, command):
                return app_name

    return None