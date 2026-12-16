
"""
NOVA Application Control Interface

Python handles command interpretation.
Native platform adapters handle application launching.
"""


def normalize_app_name(app_name):
    """Standardise an application name."""

    return app_name.strip().lower()


def launch_app(app_name):
    """
    Request the platform-specific launcher
    to open an application.
    """

    app_name = normalize_app_name(app_name)

    if not app_name:
        return {
            "success": False,
            "message": "No application name provided."
        }

    return {
        "success": False,
        "platform": "not_connected",
        "app": app_name,
        "message": "Application launcher is not connected yet."
    }
