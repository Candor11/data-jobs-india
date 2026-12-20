"""Checks for the skill, city and experience rules. Run: python -m unittest"""
import unittest

from collect import wanted
from analyse import find_city, find_skills, min_experience, role_type


class Rules(unittest.TestCase):
    def test_skills(self):
        self.assertEqual(find_skills("Strong SQL, Excel and Power BI"), ["SQL", "Excel", "Power BI"])
        self.assertEqual(find_skills("Advanced Excel is a must"), ["Excel"])
        self.assertEqual(find_skills("Python or R, A/B testing"), ["Python", "R", "A/B testing"])
        self.assertEqual(find_skills("R, Python and dbt"), ["Python", "R", "dbt"])

    def test_the_verb_excel_is_not_the_tool(self):
        self.assertEqual(find_skills("You will excel in this role"), [])
        self.assertEqual(find_skills("We help you to excel."), [])

    def test_experience(self):
        self.assertEqual(min_experience("3-5 years of experience"), 3)
        self.assertEqual(min_experience("2+ years of relevant experience"), 2)
        self.assertEqual(min_experience("Experience: 4 to 6 yrs"), 4)
        self.assertIsNone(min_experience("We were founded 10 years ago."))

    def test_only_data_jobs_are_kept(self):
        self.assertTrue(wanted("Data Analyst", "Pune"))
        self.assertTrue(wanted("Senior Business Analyst", "Bengaluru"))
        self.assertFalse(wanted("Accounts Payable Analyst", "Pune"))
        self.assertFalse(wanted("Data Analyst", "London"))

    def test_city_and_role(self):
        self.assertEqual(find_city("Bangalore, India"), "Bengaluru")
        self.assertEqual(find_city("India - Remote"), "Other or not stated")
        self.assertEqual(role_type("Senior Business Analyst"), "Business analyst")
        self.assertEqual(role_type("Data Analyst II"), "Data / BI / analytics")


if __name__ == "__main__":
    unittest.main()
