import unittest
from src.student_performance_analyze import (
    validate_marks,
    calculate_results,
    assign_grade,
    get_highest_performer
)


class TestStudentPerformance(unittest.TestCase):

    def test_validate_marks_valid(self):
        self.assertEqual(validate_marks(85), 85)
        self.assertEqual(validate_marks(75.5), 75.5)

    def test_validate_marks_below_zero(self):
        with self.assertRaises(ValueError):
            validate_marks(-5)

    def test_validate_marks_above_hundred(self):
        with self.assertRaises(ValueError):
            validate_marks(105)

    def test_validate_marks_invalid_type(self):
        with self.assertRaises(ValueError):
            validate_marks("eighty")

    def test_calculate_results(self):
        marks = [80, 90, 100]
        total, average = calculate_results(marks)

        self.assertEqual(total, 270)
        self.assertEqual(average, 90)

    def test_assign_grade_A_plus(self):
        self.assertEqual(assign_grade(95), "A+")

    def test_assign_grade_A(self):
        self.assertEqual(assign_grade(85), "A")

    def test_assign_grade_B(self):
        self.assertEqual(assign_grade(75), "B")

    def test_assign_grade_C(self):
        self.assertEqual(assign_grade(65), "C")

    def test_assign_grade_D(self):
        self.assertEqual(assign_grade(55), "D")

    def test_assign_grade_F(self):
        self.assertEqual(assign_grade(45), "F")

    def test_get_highest_performer(self):
        students = {
            "Khushi": {
                "average": 88.33
            },
            "Swara": {
                "average": 78.00
            },
            "Pranita": {
                "average": 92.50
            }
        }

        top_student = get_highest_performer(students)

        self.assertEqual(top_student[0], "Pranita")
        self.assertEqual(top_student[1]["average"], 92.50)


if __name__ == "__main__":
    unittest.main()