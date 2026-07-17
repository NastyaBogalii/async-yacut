import re
from string import ascii_letters, digits
from pathlib import Path

MAX_ORIGINAL_LENGTH = 2084
MAX_SHORT_LENGTH = 16
LENGTH_OF_RANDOM_SHORT = 6
MAX_GEN_ATTEMPTS = 36

OPENAPI_SHORT = 'openapi.yml'

SHORT_CHARS = ascii_letters + digits
RESERVED_SHORTS = ('files', OPENAPI_SHORT)

SHORT_REGEX = rf'^[{re.escape(SHORT_CHARS)}]+$'

REDIRECT_VIEW = 'redirect_view'
INDEX_ENDPOINT = 'index'

OPENAPI_PATH = Path(__file__).resolve().parent.parent / OPENAPI_SHORT
