"""Shared Flask extensions.

Keeping extensions in a separate module prevents circular imports
between app.py and Blueprint modules.
"""

from authlib.integrations.flask_client import OAuth
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect()
oauth = OAuth()