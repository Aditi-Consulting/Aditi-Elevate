Student Performance Management System

Project Description
This Python program manages student academic performance by collecting marks for three subjects, validating the entered marks, calculating total and average scores, assigning grades, and identifying the highest-performing student. The program uses exception handling to ensure that marks entered are valid and within the range of 0 to 100.

Project Structure
assessment-01/
│
├── src/
│   └── student_performance_analyze.py
├── tests/
│   └── student_analyze_test.py
│
└── README.md

Features
Accepts details for multiple students.
Validates marks entered by the user.
Calculates total and average marks.
Assigns grades based on average marks.
Displays a performance report for all students.
Identifies the highest-performing student.
Uses exception handling for invalid inputs.

Sample Input

Enter number of students: 2
 
Enter student name: Khushi
Enter marks for Subject 1: 85
Enter marks for Subject 2: 92
Enter marks for Subject 3: 88
 
Enter student name: Swara
Enter marks for Subject 1: 78
Enter marks for Subject 2: 81
Enter marks for Subject 3: 75

How to Run the Program
Make sure Python is installed on your system.
Open the terminal in the assessment-01 directory.

Run the following command:
python src/student_performance_analyze.py

To run the unit tests (from the assessment-01 directory):
python -m unittest tests.student_analyze_test -v

Enter the required student details and marks when prompted.
Expected Output

===== STUDENT PERFORMANCE REPORT =====
 
Student: Khushi
Marks: [85.0, 92.0, 88.0]
Total: 265.0
Average: 88.33
Grade: A
 
Student: Swara
Marks: [78.0, 81.0, 75.0]
Total: 234.0
Average: 78.00
Grade: B
 
===== HIGHEST PERFORMER =====
Name: Khushi
Average Marks: 88.33

Grade Criteria
Average Marks	Grade
90 - 100	A+
80 - 89	A
70 - 79	B
60 - 69	C
50 - 59	D
Below 50	F

Exception Handling
Invalid Student Count
If the number of students entered is not a valid integer:

Please enter a valid number for student count.
Invalid Marks
If marks are less than 0 or greater than 100:



Invalid input: Marks must be between 0 and 100.
If marks are not numeric:



Invalid input: Marks must be a number.
The program continues to prompt the user until valid marks are entered.

Python Concepts Used
Functions
Dictionaries
Lists (a list of student records, so students with the same name are kept separately)
Loops (for, while)
Conditional Statements (if-elif-else)
Lambda Functions
User Input (input())
Exception Handling (try-except)
Custom Validation
Mathematical Calculations
Formatted String Literals (f-strings)

Conclusion
This program demonstrates a complete student performance management system using Python. It showcases input validation, exception handling, data storage using dictionaries, grade calculation, report generation, and identification of the highest-performing student. It is a practical example of applying core Python programming concepts to solve a real-world academic evaluation problem.
