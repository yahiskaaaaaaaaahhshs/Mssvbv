import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN missing in .env")

ADMIN_ID = int(os.getenv("ADMIN_ID", "8715003522"))

SITE_URL = "https://cllsupport.org.uk"
DONATE_URL = f"{SITE_URL}/donate/"
BRAINTREE_GQL = "https://payments.braintree-api.com/graphql"
BRAINTREE_API = "https://api.braintreegateway.com"

COOLDOWN_SECONDS = 5
SINGLE_HOURLY_LIMIT = 50
MASS_HOURLY_LIMIT = 100
MASS_MAX_CARDS = 10
AUTH_RETRY = 2
REQUEST_TIMEOUT = 30

BRAND_NAME = "@SoenxV1Bot"
DEV_NAME = "@SoenxV1"
HELP_BOT = "@SoenxHelpBot"
