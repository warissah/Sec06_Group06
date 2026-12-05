"""Application settings."""

import base64
import os

SECRET_KEY = os.environ["BEACHBOARD_SECRET_KEY"]
EXPORT_KEY = base64.b64decode(os.environ["BEACHBOARD_EXPORT_KEY"])
