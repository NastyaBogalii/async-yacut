import re
from string import ascii_letters, digits

MAX_ORIGINAL_LENGTH = 2084
MAX_SHORT_LENGTH = 16
LENGTH_OF_RANDOM_SHORT = 6
MAX_ATTEMPTS = 36

LITERALS = ascii_letters + digits
RESERVED_SHORTS = ('files',)

SHORT_REGEX = rf'^[{re.escape(LITERALS)}]+$'

REDIRECT_VIEW = 'redirect_view'
