import os
import sys
import unittest

# add the src folder to the path so the tests can import the analyzer
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from student_analyzer import (
    is_valid_mark,
    calculate_total,
    calculate_average,
    assign_grade,
    find_top_students,
)


class TestStudentAnalyzer(unittest.TestCase):

    # ---- mark validation ----

    def test_valid_marks(self):
        self.assertTrue(is_valid_mark(0))
        self.assertTrue(is_valid_mark(55.5))
        self.assertTrue(is_valid_mark(100))

    def test_invalid_marks(self):
        self.assertFalse(is_valid_mark(-1))
        self.assertFalse(is_valid_mark(101))

    # ---- total and average ----

    def test_total(self):
        self.assertEqual(calculate_total([80, 70, 90]), 240)

    def test_average(self):
        self.assertEqual(calculate_average([80, 70, 90]), 80)

    def test_average_of_empty_list(self):
        self.assertEqual(calculate_average([]), 0)

    # ---- grades ----

    def test_grades(self):
        self.assertEqual(assign_grade(95), "A")
        self.assertEqual(assign_grade(80), "B")
        self.assertEqual(assign_grade(65), "C")
        self.assertEqual(assign_grade(45), "D")
        self.assertEqual(assign_grade(20), "F")

    def test_grade_boundaries(self):
        self.assertEqual(assign_grade(90), "A")
        self.assertEqual(assign_grade(75), "B")
        self.assertEqual(assign_grade(40), "D")
        self.assertEqual(assign_grade(39.9), "F")

    # ---- top students ----

    def test_top_student(self):
        students = {"Ravi": [80, 90], "Anu": [70, 60], "Kiran": [95, 85]}
        result = find_top_students(students)
        self.assertEqual(result, ["Kiran"])

    def test_top_student_tie(self):
        # both students have an average of 85
        students = {"Ravi": [80, 90], "Anu": [90, 80]}
        result = find_top_students(students)
        self.assertEqual(result, ["Ravi", "Anu"])

    def test_top_student_empty(self):
        self.assertEqual(find_top_students({}), [])


if __name__ == "__main__":
    unittest.main()