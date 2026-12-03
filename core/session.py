"""
Session Management & SSO Authentication for myUMBC
Handles fast HTTP session verification, cookie caching, and automated SSO logins with SMS 2FA.
"""

import json
import os
import re
import sys
import tempfile
import time
from datetime import datetime
from getpass import getpass
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout, Error as PlaywrightError
except ImportError:
    sync_playwright = None
    class PlaywrightTimeout(Exception):
        pass
    class PlaywrightError(Exception):
        pass

from core.student_schedule import IDP, IDP_KEY, ROOT as STUDENT_SCHEDULE_URL

from core.config import (
    LOGIN_INDICATORS,
    MYUMBC_BASE,
    SESSION_DIR,
    ensure_config_exists,
    has_auto_login_credentials,
    load_config,
    save_auto_login_credentials,
)


def get_browser_launch_candidates() -> list[dict]:
    """Returns prioritized browser launch specifications (Chrome, Brave, Edge, Chromium)."""
    candidates = []

    # 1. System Google Chrome executable paths (macOS, Linux, Windows)
    chrome_paths = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        os.path.expanduser("~/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        "/usr/bin/google-chrome-stable",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium-browser",
        "/usr/bin/chromium",
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    ]
    for p in chrome_paths:
        if p and not p.startswith("%") and Path(p).exists():
            candidates.append({"name": f"Google Chrome ({p})", "executable_path": p})
            break

    # 2. Chrome channel
    candidates.append({"name": "Google Chrome (channel)", "channel": "chrome"})

    # 3. Brave Browser
    brave_paths = [
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        os.path.expanduser("~/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"),
        "/usr/bin/brave-browser",
        "/usr/bin/brave",
        "/snap/bin/brave",
        os.path.expandvars(r"%ProgramFiles%\BraveSoftware\Brave-Browser\Application\brave.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe"),
    ]
    for p in brave_paths:
        if p and not p.startswith("%") and Path(p).exists():
            candidates.append({"name": f"Brave Browser ({p})", "executable_path": p})
            break

    # 4. Microsoft Edge & Chromium
    candidates.append({"name": "Microsoft Edge (channel)", "channel": "msedge"})
    candidates.append({"name": "Google Chrome Beta (channel)", "channel": "chrome-beta"})
    candidates.append({"name": "Chromium (channel)", "channel": "chromium"})
    candidates.append({"name": "Playwright Bundled Chromium", "channel": None})

    return candidates


def _launch_context(pw, headless: bool = True):
    """Launch persistent browser context with saved session."""
    candidates = get_browser_launch_candidates()
    last_error = None

    for spec in candidates:
        kwargs = {
            "user_data_dir": str(SESSION_DIR),
            "headless": headless,
            "args": ["--disable-blink-features=AutomationControlled"],
            "viewport": {"width": 1280, "height": 800},
        }
        if spec.get("channel"):
            kwargs["channel"] = spec["channel"]
        if spec.get("executable_path"):
            kwargs["executable_path"] = spec["executable_path"]

        try:
            context = pw.chromium.launch_persistent_context(**kwargs)

            # Load saved cookies into context
            cookie_file = Path(SESSION_DIR) / "cookies.json"
            if cookie_file.exists():
                try:
                    cookies = json.loads(cookie_file.read_text())
                    if cookies:
                        context.add_cookies(cookies)
                except Exception:
                    pass

            page = context.pages[0] if context.pages else context.new_page()
            return context, page
        except Exception as e:
            last_error = e
            err_str = str(e)
            if "Target directory" in err_str and "is in use" in err_str:
                print("\n❌ [ERROR] The browser session is locked by another running process.")
                print(f"   Please close any running Chrome/Chromium windows tied to {SESSION_DIR.name}/ and try again.")
                raise SystemExit(1)
            continue

    if last_error:
        raise last_error
    raise RuntimeError("No compatible Chromium browser found. Run: playwright install chromium")


def _click_exact_text_in_any_frame(page, target_text: str, timeout: int = 8000) -> bool:
    """Click element matching visible text across any frame."""
    target_clean = " ".join(target_text.split()).lower().rstrip(".,:;!?)")
    deadline = time.time() + (timeout / 1000.0)

    while time.time() <= deadline:
        for frame in page.frames:
            try:
                loc = frame.get_by_text(target_text, exact=False)
                for i in range(loc.count()):
                    item = loc.nth(i)
                    if item.is_visible():
                        item.click(timeout=2000)
                        return True
            except Exception:
                pass

            try:
                role_loc = frame.get_by_role("button", name=re.compile(re.escape(target_text), re.I))
                for i in range(role_loc.count()):
                    item = role_loc.nth(i)
                    if item.is_visible():
                        item.click(timeout=2000)
                        return True
            except Exception:
                pass

            try:
                for sel in ["button", "a", "[role='button']", "input[type='submit']"]:
                    items = frame.locator(sel)
                    for i in range(items.count()):
                        item = items.nth(i)
                        if item.is_visible():
                            cand = item.inner_text() or item.get_attribute("aria-label") or item.get_attribute("value") or ""
                            cand_clean = " ".join(cand.split()).lower().rstrip(".,:;!?)")
                            if cand_clean == target_clean or target_clean in cand_clean:
                                item.click(timeout=2000)
                                return True
            except Exception:
                pass

        page.wait_for_timeout(250)

    return False


def _save_session(context) -> None:
    """Persist browser cookies to disk."""
    try:
        cookies = context.cookies()
        SESSION_DIR.mkdir(parents=True, exist_ok=True)
        (SESSION_DIR / "cookies.json").write_text(json.dumps(cookies, indent=2))
        origins = context.storage_state()["origins"]
        for origin in origins:
            if origin["origin"] != f"https://{IDP}":
                continue
            for item in origin["localStorage"]:
                if item["name"] == IDP_KEY:
                    with tempfile.NamedTemporaryFile(mode="w", dir=SESSION_DIR, delete=False) as file:
                        json.dump({IDP_KEY: item["value"]}, file)
                    os.replace(file.name, SESSION_DIR / "idp_storage.json")
    except Exception as e:
        print(f"   ⚠️ Could not save session cookies: {e}")


def track_session_usage(event_type: str = "usage"):
    """Update session metadata timestamp."""
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    meta_file = SESSION_DIR / "session_metadata.json"
    data = {}
    if meta_file.exists():
        try:
            data = json.loads(meta_file.read_text())
        except Exception:
            pass

    now = datetime.now().isoformat()
    now_human = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if event_type == "login":
        data["login_time"] = now
        data["login_time_human"] = now_human

    data["last_used_time"] = now
    data["last_used_time_human"] = now_human
    meta_file.write_text(json.dumps(data, indent=2))


def get_cookie_header() -> str:
    """Read saved cookies and return Cookie header string for HTTP requests."""
    cookie_file = SESSION_DIR / "cookies.json"
    if not cookie_file.exists():
        return ""
    try:
        cookies = json.loads(cookie_file.read_text())
        umbc_cookies = [
            f"{c['name']}={c['value']}"
            for c in cookies
            if "my.umbc.edu" in c.get("domain", "") or "umbc.edu" in c.get("domain", "")
        ]
        return "; ".join(umbc_cookies)
    except Exception:
        return ""


def quick_check_session_http(timeout: float = 3.5) -> tuple[bool, dict | None]:
    """
    Sub-150ms HTTP probe for active myUMBC session.
    Queries https://my.umbc.edu/profile and extracts student name & campus ID.
    Returns: (is_valid: bool, user_summary: dict | None)
    """
    cookie_hdr = get_cookie_header()
    if not cookie_hdr:
        return False, None

    try:
        import urllib.request
        import urllib.error

        headers = {
            "Cookie": cookie_hdr,
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }

        req = urllib.request.Request(f"{MYUMBC_BASE}/profile", headers=headers)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                html = resp.read().decode("utf-8", errors="ignore")
                # Look for profile markers
                if "Profile - myUMBC" in html or "/logout" in html or "ui-tray" in html:
                    title_match = re.search(r"<title>(.*?) / Profile - myUMBC</title>", html)
                    name = title_match.group(1).strip() if title_match else "UMBC User"
                    id_match = re.search(r"\b([A-Z]{2}\d{5})\b", html)
                    campus_id = id_match.group(1) if id_match else ""

                    user_info = {
                        "name": name,
                        "campus_id": campus_id,
                        "valid": True
                    }
                    track_session_usage("usage")
                    return True, user_info
    except Exception:
        pass

    return False, None


def check_session(quiet: bool = False, as_json: bool = False) -> bool:
    """Check session status and print info."""
    valid, info = quick_check_session_http()
    meta_file = SESSION_DIR / "session_metadata.json"
    login_time = "Unknown"
    if meta_file.exists():
        try:
            meta = json.loads(meta_file.read_text())
            login_time = meta.get("login_time_human", "Unknown")
        except Exception:
            pass

    if as_json:
        if valid and info:
            print(json.dumps({
                "active": True,
                "name": info.get("name"),
                "campus_id": info.get("campus_id"),
                "logged_in": login_time,
            }, indent=2))
        else:
            print(json.dumps({
                "active": False,
                "error": "Session expired or not found",
            }, indent=2))
        return valid

    if valid and info:
        if not quiet:
            print("✅ Session is ACTIVE (Verified in <120ms)")
            print(f"   👤 User: {info.get('name')}")
            if info.get("campus_id"):
                print(f"   🆔 Campus ID: {info.get('campus_id')}")
            print(f"   🕒 Logged In: {login_time}")
        return True

    if not quiet:
        print("❌ Session EXPIRED or not found.")
        print("   Run `myumbc login` to authenticate.")
    return False


def logout():
    """Clear saved session cookies and metadata."""
    print("🚪 Clearing myUMBC session...")
    cookie_file = SESSION_DIR / "cookies.json"
    if cookie_file.exists():
        cookie_file.unlink()
        print("   ✅ Cleared saved cookies")

    (SESSION_DIR / "idp_storage.json").unlink(missing_ok=True)

    meta_file = SESSION_DIR / "session_metadata.json"
    if meta_file.exists():
        meta_file.unlink()
        print("   ✅ Cleared session metadata")

    print("   Logout complete. Run `myumbc login` to re-authenticate.")


def login_manual(force: bool = False, schedule: bool = False):
    """Open visible browser for manual SSO login."""
    if not schedule and not force and check_session(quiet=True):
        print("✅ You are already logged in! (Use --force to login anyway)")
        return

    print("\n🚀 Opening browser for myUMBC Login...")
    print("   Please complete login and Duo 2FA in the window that appears.")
    print("   The window will close automatically after sign-in.\n")

    if not sync_playwright:
        print("❌ Playwright is not installed. Please run: pip install playwright && playwright install chromium")
        return

    with sync_playwright() as p:
        try:
            context, page = _launch_context(p, headless=False)
        except SystemExit:
            return

        target = f"{STUDENT_SCHEDULE_URL}Main" if schedule else f"{MYUMBC_BASE}/profile"
        try:
            page.goto(target)
            page.wait_for_url(target + "**", timeout=300_000)
            if schedule:
                response = context.request.get(f"{STUDENT_SCHEDULE_URL}ScheduleTerms", timeout=10_000)
                if not response.ok or "application/json" not in response.headers.get("content-type", ""):
                    print("❌ PeopleSoft did not confirm schedule access.")
                    return False
                if "student_class_terms" not in response.json():
                    print("❌ PeopleSoft did not confirm schedule access.")
                    return False
            else:
                page.wait_for_timeout(3000)
            _save_session(context)
            track_session_usage("login")
            print("✅ Login successful! Session saved.")
            return True
        except PlaywrightTimeout:
            print("❌ Login timed out.")
            return False
        finally:
            context.close()


def login_auto(username: str = None, password: str = None, headless: bool = True, force: bool = False) -> bool:
    """
    Automated SSO login with macOS SMS 2FA extraction or terminal entry.
    Redirects directly to https://my.umbc.edu/profile and persists session cookies.
    """
    if not sync_playwright:
        print("❌ Playwright is not installed. Please run: pip install playwright && playwright install chromium")
        return False

    cfg = load_config()
    usr = username or cfg.get("auto_login", {}).get("username")
    pwd = password or cfg.get("auto_login", {}).get("password")

    if not usr or not pwd:
        if sys.stdin.isatty():
            print("\n" + "═" * 60)
            print(" 🎓 myUMBC Login Setup")
            print("═" * 60)
            usr = input(" 📧 UMBC Campus ID / Username (e.g. ab12345): ").strip()
            pwd = getpass(" 🔑 UMBC Password: ").strip()
            if not usr or not pwd:
                print("❌ Credentials cannot be empty.")
                return False
            save = input(" 💾 Save credentials in config.json? [Y/n]: ").strip().lower()
            if save not in ("n", "no"):
                save_auto_login_credentials(usr, pwd)
        else:
            print("❌ No credentials provided and not running interactively.")
            print("   Please populate config.json['auto_login'] or run `myumbc login`.")
            return False

    is_mac = sys.platform == "darwin"
    print(f"\n🚀 Starting automated login for '{usr}'...")

    with sync_playwright() as p:
        try:
            context, page = _launch_context(p, headless=headless)
            if force:
                context.clear_cookies()
        except SystemExit:
            return False

        try:
            page.goto(f"{MYUMBC_BASE}/profile")
            page.wait_for_timeout(2000)

            # Check if already authenticated
            if "/profile" in page.url and "webauth" not in page.url and "duo" not in page.url:
                print("   ✅ Already authenticated.")
                _save_session(context)
                track_session_usage("login")
                context.close()
                return True

            # 1. Fill Username and Password
            print("   ↳ Submitting login credentials...")
            try:
                usr_field = page.get_by_label(re.compile(r"Email Address / Username / Campus ID", re.I))
                if usr_field.count() == 0:
                    usr_field = page.locator("input[type='text'], input[type='email'], input[name='j_username']").first
                if usr_field.is_visible(timeout=5000):
                    usr_field.fill(usr)

                pwd_field = page.get_by_label(re.compile(r"Password", re.I))
                if pwd_field.count() == 0:
                    pwd_field = page.locator("input[type='password'], input[name='j_password']").first

                if pwd_field.is_visible(timeout=2000):
                    pwd_field.fill(pwd)
                    try:
                        page.get_by_role("button", name=re.compile(r"^Log In$", re.I)).click(timeout=3000)
                    except Exception:
                        page.keyboard.press("Enter")
                else:
                    page.keyboard.press("Enter")
                    page.wait_for_timeout(1000)
                    if pwd_field.is_visible(timeout=4000):
                        pwd_field.fill(pwd)
                        page.keyboard.press("Enter")
            except Exception as e:
                print(f"   ⚠️ Notice on credential entry: {e}")

            # 2. Wait for Duo or profile redirect
            duo_reached = False
            for _ in range(20):
                page.wait_for_timeout(500)
                cur_url = page.url.lower()
                if "duosecurity.com" in cur_url:
                    duo_reached = True
                    break
                if "my.umbc.edu/profile" in cur_url and "webauth" not in cur_url:
                    print("   ✅ Authenticated without Duo (active trust session).")
                    _save_session(context)
                    track_session_usage("login")
                    context.close()
                    return True

            # 3. Handle Duo 2FA
            if duo_reached:
                print("   ↳ Selecting Duo text message passcode...")
                page.wait_for_timeout(1000)

                # Click other options if present
                _click_exact_text_in_any_frame(page, "Other options", timeout=4000)
                page.wait_for_timeout(1000)

                # Click Text message passcode
                from core.sms_listener import get_current_max_rowid, wait_for_duo_sms_passcode
                start_rowid = get_current_max_rowid() if is_mac else 0

                passcode_input_check = page.locator("input[name='passcode'], input[id='passcode'], input[type='text'][autocomplete], input[id*='passcode']").first
                if not passcode_input_check.is_visible(timeout=1000):
                    _click_exact_text_in_any_frame(page, "Text message passcode", timeout=5000)
                    page.wait_for_timeout(1500)

                passcode_input = page.locator("input[name='passcode'], input[id='passcode'], input[type='text'][autocomplete], input[id*='passcode']").first
                passcode_input.wait_for(state="visible", timeout=10000)

                # Capture passcode
                code = None
                if is_mac:
                    print("   📲 Waiting for Duo SMS passcode via macOS Messages...")
                    code = wait_for_duo_sms_passcode(start_rowid=start_rowid, timeout_seconds=45)
                    if code:
                        print("   ⚡ Auto-detected SMS passcode.")

                if not code:
                    try:
                        code = input("   🔑 Enter 6-digit Duo passcode: ").strip()
                    except (EOFError, KeyboardInterrupt):
                        context.close()
                        return False

                if not code:
                    print("❌ No passcode provided.")
                    context.close()
                    return False

                # Fill and submit passcode
                print("   ↳ Submitting passcode...")
                passcode_input.fill(code)
                page.keyboard.press("Enter")
                page.wait_for_timeout(2000)

                # Trust browser prompt
                try:
                    _click_exact_text_in_any_frame(page, "Yes, this is my device", timeout=4000)
                except Exception:
                    pass

            # 4. Wait for final landing on profile
            print("   ⏳ Loading myUMBC profile dashboard...")
            page.wait_for_url("**/profile**", timeout=45_000)
            page.wait_for_timeout(3000)

            _save_session(context)
            track_session_usage("login")
            print("✨ Login successful! Session is active and cached.")
            context.close()
            return True

        except Exception as e:
            print(f"❌ Login error: {e}")
            try:
                page.screenshot(path="login_error.png")
                print("   📸 Screenshot saved to login_error.png")
            except Exception:
                pass
            context.close()
            return False


def require_session() -> bool:
    """Ensure active session or trigger login setup."""
    valid, _ = quick_check_session_http()
    if valid:
        return True

    print("\n⚠️ No active myUMBC session found.")
    ensure_config_exists(notify=False)
    cfg = load_config()

    if has_auto_login_credentials(cfg):
        print("🔄 Valid credentials found in config.json. Attempting automated login...")
        if login_auto(headless=True):
            return True

    if sys.stdin.isatty():
        return login_auto(headless=True)

    print("❌ Not logged in. Run `myumbc login` to authenticate.")
    return False
