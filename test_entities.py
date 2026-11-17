from entity_engine import extract_app_name

commands = [
    "Open Chrome",
    "Please launch WhatsApp",
    "Start Microsoft Edge",
    "I want to use Firefox",
    "Open YouTube",
    "Open Spotify"
]

print("\nNOVA ENTITY EXTRACTION TEST\n")

for command in commands:

    app = extract_app_name(command)

    print(f"Command: {command}")
    print(f"Application: {app}")
    print("-" * 40)