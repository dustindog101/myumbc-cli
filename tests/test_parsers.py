"""
Unit tests for myUMBC HTML parsers.
"""

import unittest
from core.parsers import (
    parse_about,
    parse_billing,
    parse_degree,
    parse_events,
    parse_financial_aid,
    parse_grades,
    parse_notifications,
    parse_people_search,
    parse_profile_overview,
    parse_registration,
)


class TestParsers(unittest.TestCase):

    def test_parse_about(self):
        sample_html = """
        <html>
          <head><title>Jane Doe / About - myUMBC</title></head>
          <body>
            <main>
              <div>About Last verified 3 months ago Verify</div>
              <div>Campus Id AB12345 Username jd123 Library ID 21429000000000</div>
              <div>Email jd123@umbc.edu jane.doe@umbc.edu</div>
            </main>
          </body>
        </html>
        """
        data = parse_about(sample_html)
        self.assertEqual(data["name"], "Jane Doe")
        self.assertEqual(data["campus_id"], "AB12345")
        self.assertEqual(data["username"], "jd123")
        self.assertEqual(data["library_id"], "21429000000000")
        self.assertEqual(data["primary_email"], "jd123@umbc.edu")
        self.assertIn("Last verified 3 months ago", data["verification_status"])

    def test_parse_degree(self):
        sample_html = """
        <html>
          <head><title>Degree - myUMBC</title></head>
          <body>
            <main>
              <table>
                <tr><td>Computer Science - BS Major</td><td>Dr. Smith Advisor</td></tr>
              </table>
              <div>82% on track Completed 50% Planned 20% Registered 12% Unplanned 18%</div>
              <a href="/go/degree-audit">Degree Audit</a>
            </main>
          </body>
        </html>
        """
        data = parse_degree(sample_html)
        self.assertEqual(data["major"], "Computer Science - BS")
        self.assertIn("Dr. Smith", data["advisors"])
        self.assertIn("82%", data["progress_pct"])
        self.assertEqual(data["breakdown"].get("Completed"), "50%")
        self.assertEqual(len(data["links"]), 1)

    def test_parse_billing(self):
        sample_html = """
        <html>
          <body>
            <main>
              <div>Due Now $1,250.00 Total Balance $1,300.50 Residency Status: In-State</div>
              <a href="/go/payments-and-billing">Payments & Billing</a>
            </main>
          </body>
        </html>
        """
        data = parse_billing(sample_html)
        self.assertEqual(data["due_now"], "$1,250.00")
        self.assertEqual(data["total_balance"], "$1,300.50")
        self.assertEqual(data["residency_status"], "In-State")
        self.assertEqual(len(data["links"]), 1)

    def test_parse_grades(self):
        sample_html = """
        <html>
          <body>
            <main>
              <dl>
                <dt>Cumulative GPA</dt>
                <dd>3.850</dd>
              </dl>
              <a href="/go/transcript">Official Transcript</a>
            </main>
          </body>
        </html>
        """
        data = parse_grades(sample_html)
        self.assertEqual(data["cumulative_gpa"], "3.850")
        self.assertEqual(len(data["links"]), 1)

    def test_parse_financial_aid(self):
        sample_html = """
        <html>
          <body>
            <main>
              <table>
                <tr><th>Standard</th><th>Required</th><th>Current</th></tr>
                <tr><td>Cumulative GPA</td><td>2.000</td><td>3.850</td></tr>
                <tr><td>Progress Towards Degree</td><td>60%</td><td>90%</td></tr>
              </table>
              <div>You have 0 To Dos Financial Aid Counselor Amanda Coppock</div>
              <a href="/go/financialaid-accept-decline">Accept / Decline Awards</a>
            </main>
          </body>
        </html>
        """
        data = parse_financial_aid(sample_html)
        self.assertEqual(len(data["sap_metrics"]), 2)
        self.assertEqual(data["sap_metrics"][0]["current"], "3.850")
        self.assertEqual(data["counselor"], "Amanda Coppock")

    def test_parse_people_search(self):
        sample_html = """
        <html>
          <body>
            <div class="people-result">
              <div class="people-result__name">Jane Smith (she/her)</div>
              <div class="people-result__pronouns">(she/her)</div>
              <div class="people-result__identity-text">Jane Smith Associate Professor Physics</div>
              <div class="people-result__contact">jsmith@umbc.edu 410-455-0000 Physics Building 201</div>
            </div>
          </body>
        </html>
        """
        results = parse_people_search(sample_html)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["name"], "Jane Smith")
        self.assertEqual(results[0]["email"], "jsmith@umbc.edu")
        self.assertEqual(results[0]["phone"], "410-455-0000")


if __name__ == "__main__":
    unittest.main()
