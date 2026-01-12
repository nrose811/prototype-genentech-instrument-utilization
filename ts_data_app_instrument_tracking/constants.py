import os

RECOMMENDED_LABELS = {
    "instrument_serial_number": "instrument_serial_number",
    "instrument_model": "instrument_model",
    "instrument_name": "instrument_name",
    "instrument_type": "instrument_type",
    "instrument_identifier": "instrument_identifier",
}

EMPTY_VALUE = "__empty__"

# Development mode configuration
# Set DEVELOPMENT_MODE=true in environment to use mock data instead of Athena
DEVELOPMENT_MODE = os.environ.get("DEVELOPMENT_MODE", "false").lower() in [
    "true",
    "1",
    "yes",
]
