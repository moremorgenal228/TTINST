import os

BOT_TOKEN = os.getenv('BOT_TOKEN')  # must be set in Render env
REQUIRED_CHANNELS = [
    "@nutsgirl",
    "@zagruzchik",
    "@1offer",
    "@2offer",
    "@3offer",
]

# external parsers (may be changed later)
INSTAGRAM_API = "https://saveig.app/api/ajaxSearch"
TIKTOK_API = "https://www.tikwm.com/api/"
