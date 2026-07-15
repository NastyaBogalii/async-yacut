import re
from string import ascii_letters, digits

MAX_ORIGINAL_LENGTH = 2083
MAX_SHORT_LENGTH = 16
LENGTH_OF_RANDOM_SHORT = 6
MAX_ATTEMPTS = 50

LITERALS = ascii_letters + digits
BANNED_NAME = ('files',)

SHORT_REGEX = rf'^[{re.escape(LITERALS)}]+$'

REDIRECT_VIEW = 'redirect_view'