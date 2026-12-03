"""Read UMBC's public Schedule of Classes through its HighPoint web interface."""

import base64
from http.cookiejar import CookieJar
import json
import re
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, build_opener


SEARCH_URL = (
    "https://csprd-web.psg.umbc.edu/psc/ps/EMPLOYEE/SA/s/"
    "WEBLIB_HCX_CM.H_CLASS_SEARCH.FieldFormula.IScript_"
)
PUBLIC_SCHEDULE = "https://umbc.edu/go/class-search-public"
COURSE_CODE = re.compile(r"([A-Z]+)\s*(\d+[A-Z]*)", re.IGNORECASE)


class ScheduleClient:
    def __init__(self):
        # The public portal sets its own anonymous cookies. Keep them in memory.
        self.opener = build_opener(HTTPCookieProcessor(CookieJar()))
        browse_url = SEARCH_URL.replace("H_CLASS_SEARCH", "H_BROWSE_CLASSES")
        with self.opener.open(f"{browse_url}Main?institution=UMBC1", timeout=15) as response:
            page = response.read().decode("utf-8")
        bootstrap = re.search(r"\bwindow\.highpoint\s*=.*?atob\(`([^`]+)`", page)
        if not bootstrap:
            raise ValueError("UMBC returned an unexpected class search page.")
        data = json.loads(base64.b64decode(bootstrap[1], validate=True))
        self.terms = [
            {"code": term["strm"], "name": term["descr"]}
            for term in data["terms"]
        ]
        self.default_term = data["default_term"]

    def _read(self, action, **params):
        with self.opener.open(f"{SEARCH_URL}{action}?{urlencode(params)}", timeout=15) as response:
            return response.read()

    def resolve_term(self, term):
        target = " ".join(term.casefold().split()) if term else self.default_term
        for entry in self.terms:
            if target in (entry["code"], entry["name"].casefold()):
                return entry
        raise ValueError(f"Unknown term {term!r}. Run 'myumbc classes --terms'.")

    def search(self, query, term, career, open_only, class_number):
        params = {"institution": "UMBC1", "term": term["code"], "x_acad_career": career,
                  "enrl_stat": "O" if open_only else ""}
        if class_number is not None:
            params["class_nbr"] = class_number
        elif course := COURSE_CODE.fullmatch(query):
            params.update(subject=course[1].upper(), catalog_nbr=course[2].upper())
        elif re.fullmatch(r"[A-Za-z]{2,5}", query):
            # Distinguish real subject codes from short keywords such as "math" or "data".
            options = json.loads(self._read("ClassSearchOptions", institution="UMBC1",
                                            term=term["code"], x_acad_career=career))
            if any(subject["subject"] == query.upper() for subject in options["subjects"]):
                params["subject"] = query.upper()
            else:
                params["keyword"] = query
        else:
            params["keyword"] = query

        first_page = json.loads(self._read("ClassSearch", **params, page=1))
        sections = list(first_page["classes"])
        for page in range(2, first_page["pageCount"] + 1):
            sections.extend(json.loads(self._read("ClassSearch", **params, page=page))["classes"])
        if open_only:
            sections = [section for section in sections if section["enrl_stat"] == "O"]
        return sections
