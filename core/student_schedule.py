"""Read the signed-in student's PeopleSoft schedule."""

from datetime import datetime
from http.cookiejar import Cookie, CookieJar
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, HTTPCookieProcessor, build_opener
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

from core.config import SESSION_DIR
from core.schedule import ScheduleClient


HOST = "csprd-web.ps.umbc.edu"
IDP = "webauth.umbc.edu"
ROOT = f"https://{HOST}/psc/ps/EMPLOYEE/SA/s/WEBLIB_HCX_EN.H_SCHEDULE.FieldFormula.IScript_"
IDP_KEY = "shib_idp_session_ss"
DAYS = (("mon", "Mo"), ("tues", "Tu"), ("wed", "We"), ("thurs", "Th"),
        ("fri", "Fr"), ("sat", "Sa"), ("sun", "Su"))


class ScheduleLoginRequired(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _read_saved(path: Path, default):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return default


class StudentScheduleClient:
    def __init__(self, session_dir=SESSION_DIR, blackboard_dir=None):
        if blackboard_dir is None:
            blackboard_dir = session_dir.resolve().parent.parent / "blackboard-scraper" / ".session"
        for directory in (session_dir, blackboard_dir):
            cookies = _read_saved(directory / "cookies.json", [])
            if not cookies:
                continue
            self.storage = _read_saved(directory / "idp_storage.json", {})
            jar = CookieJar()
            for cookie in cookies:
                domain = cookie["domain"]
                if domain.lstrip(".") not in (HOST, IDP, "umbc.edu"):
                    continue
                expires = cookie["expires"] if cookie["expires"] > 0 else None
                jar.set_cookie(Cookie(
                    0, cookie["name"], cookie["value"], None, False, domain, True,
                    domain.startswith("."), cookie["path"], True, cookie["secure"],
                    expires, expires is None, None, None, {},
                ))
            self.opener = build_opener(HTTPCookieProcessor(jar), NoRedirect())
            try:
                self.terms = self._read("ScheduleTerms")["student_class_terms"]
                return
            except ScheduleLoginRequired:
                continue
        raise ScheduleLoginRequired()

    def _read(self, action, **params):
        url = ROOT + action
        if params:
            url += "?" + urlencode(params)
        data = None
        for _ in range(12):
            target = urlsplit(url)
            if target.scheme != "https" or target.netloc not in (HOST, IDP):
                raise ScheduleLoginRequired()
            try:
                response = self.opener.open(url, data=data, timeout=10)
            except HTTPError as error:
                with error:
                    if error.code in (301, 302, 303, 307, 308) and error.headers.get("Location"):
                        url = urljoin(url, error.headers["Location"])
                        if error.code not in (307, 308):
                            data = None
                        continue
                    if error.code in (401, 403):
                        raise ScheduleLoginRequired() from None
                    raise RuntimeError(f"PeopleSoft sign-in returned HTTP {error.code}.") from None
            with response:
                if target.hostname == HOST and response.headers.get_content_type() == "application/json":
                    return json.load(response)
                form = BeautifulSoup(response.read(), "html.parser").find("form")

            if not form or form.select_one("input[type=password]"):
                raise ScheduleLoginRequired()
            fields = {field["name"]: field.get("value", "") for field in form.select("input[name]")}
            storage_field = f"shib_idp_ls_value.{IDP_KEY}"
            if target.hostname == IDP and storage_field in fields:
                if IDP_KEY not in self.storage:
                    raise ScheduleLoginRequired()
                fields.update({
                    storage_field: self.storage[IDP_KEY],
                    f"shib_idp_ls_success.{IDP_KEY}": "true",
                    "shib_idp_ls_supported": "true",
                })
            elif not ({"SAMLRequest", "SAMLResponse", "_eventId_proceed"} & fields.keys()):
                raise ScheduleLoginRequired()
            url = urljoin(url, form.get("action", ""))
            data = urlencode(fields).encode()
        raise ScheduleLoginRequired()

    def default_term(self):
        today = datetime.now(ZoneInfo("America/New_York")).date().isoformat()
        ordered = sorted(self.terms, key=lambda term: term["begin_dt"])
        if not ordered:
            raise ValueError("Specify --term to check a published term.")
        started = [term for term in ordered if term["begin_dt"] <= today]
        return (started or ordered[:1])[-1]

    def schedule(self, term):
        if term is None:
            code = self.default_term()["strm"]
        else:
            requested = " ".join(term.casefold().split())
            known = next((t["strm"] for t in self.terms
                          if requested in (t["strm"], t["descr"].casefold())), None)
            code = known or ScheduleClient().resolve_term(term)["code"]
        payload = self._read("ScheduleByTerm", x_term=code)
        if not payload.get("student_id") or payload.get("term") != code or not payload.get("term_descr"):
            raise ValueError("PeopleSoft did not verify the requested student's term.")
        return {
            "term": {"code": code, "name": payload["term_descr"]},
            "sections": parse_student_sections(payload["class_schedule"]),
        }


def parse_student_sections(rows):
    sections = {}
    for row in rows:
        status = row["stdnt_enrl_status"]
        if status not in ("E", "W"):
            continue
        key = (row["institution"], row["class_nbr"], status)
        section = sections.setdefault(key, {
            "subject": row["subject"], "catalog_nbr": row["catalog_nbr"], "descr": row["class_descr"],
            "class_nbr": row["class_nbr"], "class_section": row["class_section"], "component": row["component"],
            "instruction_mode_descr": row["instruction_mode"],
            "status": "Enrolled" if status == "E" else "Waitlisted",
            "instructors": [], "meetings": [],
        })
        if status == "W":
            section["waitlist_position"] = row["waitlist_position"]
        names = (name.strip() for name in row["instructor"].split(","))
        for name in names:
            if name and name != "-" and {"name": name} not in section["instructors"]:
                section["instructors"].append({"name": name})
        meeting = {
            "days": "".join(label for day, label in DAYS if row[day] == "Y"),
            "start_time": row["meeting_time_start"], "end_time": row["meeting_time_end"],
            "facility_descr": row["facility_descr"] or row["room"],
            "start_dt": row["start_dt"], "end_dt": row["end_dt"],
        }
        if meeting not in section["meetings"]:
            section["meetings"].append(meeting)
    return sorted(sections.values(), key=lambda s: (s["subject"], s["catalog_nbr"], s["class_section"]))
