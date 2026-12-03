import unittest

from core.student_schedule import parse_student_sections


class StudentScheduleTests(unittest.TestCase):
    def test_groups_meetings_and_keeps_waitlist_distinct(self):
        monday = {
            "institution": "UMBC1", "subject": "TEST", "catalog_nbr": "101",
            "class_nbr": 1, "class_section": "01", "class_descr": "Example Course",
            "stdnt_enrl_status": "E", "component": "LEC", "instruction_mode": "Hybrid",
            "instructor": "Example Teacher", "mon": "Y", "tues": "N", "wed": "N",
            "thurs": "N", "fri": "N", "sat": "N", "sun": "N", "facility_descr": "Room 101",
            "room": "101", "meeting_time_start": "09.00.00.000000",
            "meeting_time_end": "09.50.00.000000", "start_dt": "2027-01-25",
            "end_dt": "2027-05-07",
        }
        wednesday = dict(monday, mon="N", wed="Y", facility_descr="", room="")
        waitlisted = dict(monday, class_nbr=2, class_section="02", stdnt_enrl_status="W",
                          waitlist_position=3)
        dropped = dict(monday, class_nbr=3, stdnt_enrl_status="D")

        enrolled, waiting = parse_student_sections([monday, wednesday, monday, waitlisted, dropped])

        self.assertEqual(enrolled["status"], "Enrolled")
        self.assertEqual([meeting["days"] for meeting in enrolled["meetings"]], ["Mo", "We"])
        self.assertEqual(enrolled["instructors"], [{"name": "Example Teacher"}])
        self.assertEqual(waiting["status"], "Waitlisted")
        self.assertEqual(waiting["waitlist_position"], 3)
