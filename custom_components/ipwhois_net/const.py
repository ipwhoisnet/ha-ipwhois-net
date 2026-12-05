"""Constants for the IPWHOIS.net integration."""

from datetime import timedelta

DOMAIN = "ipwhois_net"
ENDPOINT = "https://ipwhois.net/api/ext/v1/lookup.php"
CONF_API_KEY = "api_key"
CONF_SCAN_MINUTES = "scan_minutes"
DEFAULT_SCAN_MINUTES = 60
MIN_SCAN_MINUTES = 15
DEFAULT_INTERVAL = timedelta(minutes=DEFAULT_SCAN_MINUTES)
VERSION = "1.0.0"
