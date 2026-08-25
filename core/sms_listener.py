"""
macOS SMS / iMessage 2FA Listener
Reads the local macOS chat database (~/Library/Messages/chat.db) to extract
real-time Duo 6-digit verification codes with zero manual copy-pasting.
"""

import os
import re
import sqlite3
import sys
import time
from pathlib import Path
from typing import Optional

PASSCODE_REGEX = re.compile(r"\b(\d{6})\b")
DUO_KEYWORD_REGEX = re.compile(r"duo|passcode|verification|code|login|umbc", re.IGNORECASE)

CHAT_DB_PATH = Path(os.path.expanduser("~/Library/Messages/chat.db"))


def get_current_max_rowid() -> int:
    """Returns the current highest message ROWID in chat.db on macOS."""
    if sys.platform != "darwin" or not CHAT_DB_PATH.exists():
        return 0
    try:
        conn = sqlite3.connect(f"file:{CHAT_DB_PATH}?mode=ro", uri=True)
        cursor = conn.cursor()
        cursor.execute("SELECT MAX(ROWID) FROM message")
        res = cursor.fetchone()
        conn.close()
        return res[0] if (res and res[0] is not None) else 0
    except Exception:
        return 0


def wait_for_duo_sms_passcode(
    start_rowid: int = 0,
    after_unix_timestamp: float = 0,
    timeout_seconds: int = 90,
    poll_interval: float = 1.0,
) -> Optional[str]:
    """
    Polls ~/Library/Messages/chat.db for newly arriving Duo 2FA SMS messages.
    Returns 6-digit string if found, or None if timed out.
    """
    if sys.platform != "darwin":
        return None

    if not CHAT_DB_PATH.exists():
        return None

    deadline = time.time() + timeout_seconds

    while time.time() < deadline:
        try:
            conn = sqlite3.connect(f"file:{CHAT_DB_PATH}?mode=ro", uri=True)
            cursor = conn.cursor()

            query = """
                SELECT ROWID, text, date
                FROM message
                WHERE ROWID > ?
                ORDER BY ROWID DESC
                LIMIT 10
            """
            cursor.execute(query, (start_rowid,))
            rows = cursor.fetchall()
            conn.close()

            for rowid, text, msg_date in rows:
                if not text:
                    continue
                # Check for Duo / passcode keywords and 6-digit match
                if DUO_KEYWORD_REGEX.search(text):
                    match = PASSCODE_REGEX.search(text)
                    if match:
                        return match.group(1)
                else:
                    # Generic 6-digit code check if incoming SMS
                    match = PASSCODE_REGEX.search(text)
                    if match:
                        return match.group(1)

        except sqlite3.OperationalError:
            # Full Disk Access or DB locked; continue polling
            pass
        except Exception:
            pass

        time.sleep(poll_interval)

    return None
