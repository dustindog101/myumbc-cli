"""
myUMBC Modular DOM Parsers
"""

from .about import parse_about
from .billing import parse_billing
from .degree import parse_degree
from .events import parse_events
from .financialaid import parse_financial_aid
from .grades import parse_grades
from .notifications import parse_notifications
from .people import parse_people_search
from .profile import parse_profile_overview
from .registration import parse_registration

__all__ = [
    "parse_about",
    "parse_billing",
    "parse_degree",
    "parse_events",
    "parse_financial_aid",
    "parse_grades",
    "parse_notifications",
    "parse_people_search",
    "parse_profile_overview",
    "parse_registration",
]
