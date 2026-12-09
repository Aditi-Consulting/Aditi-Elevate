# Assessment 03 – Student Performance Analyzer

## Participant
Name: Jayaramakrishna Medisetti
GitHub username: jayaram-aditi

## Assessment
Learning area: Python
Chapter: 01 – Python
Assessment: 03 – Student Performance Analyzer

## Objective
Develop a Python application that accepts student names and marks and produces a performance report. The application must:
- Store student data using appropriate Python data structures.
- Calculate total marks and average marks.
- Assign grades based on the average.
- Display the highest-performing student.
- Validate that marks are between 0 and 100.
- Handle invalid user input.
- Include at least three reusable functions.
- Include at least five unit tests.
- Include a README file explaining how to execute the application.

## Approach
- **Data structure:** student data is stored in a dictionary where the key is the student name and the value is a list of that student's marks, for example `{"Ravi": [80, 90]}`. A dictionary makes it easy to look up a student and prevents duplicate names.
- **Functions:**
  - `is_valid_mark(mark)` checks that a mark is between 0 and 100.
  - `calculate_total(marks)` and `calculate_average(marks)` do the calculations.
  - `assign_grade(average)` returns the grade using if/elif conditions.
  - `find_top_students(students)` returns the student(s) with the highest average. A list is returned because two students can have the same average.
  - `get_positive_number()`, `get_student_name()` and `get_mark()` keep asking until the user enters valid input.
  - `display_report(students)` prints the report.
- **Input validation:** `try/except ValueError` handles text entered where a number is expected. Marks outside 0–100, empty names, duplicate names and counts less than 1 are rejected with a message, and the user is asked again.
- **Grading scale (based on the average):**

| Average | Grade |
|---|---|
| 90 and above | A |
| 75 to below 90 | B |
| 60 to below 75 | C |
| 40 to below 60 | D |
| Below 40 | F |

## Setup
- Python version: 3.14.3
- Dependencies: None (standard library only, `unittest` is built in)
- Configuration/environment variables: None

## How to run
From the assessment folder (`assessment-03-python`):

Run the application:

    python .\src\student_analyzer.py

Enter the number of students, the number of subjects, then each student's name and marks when prompted.

Run the unit tests:

    python .\tests\test_student_analyzer.py

(`python -m unittest discover -s tests -v` also works and shows each test name.)

## Validation and results
**Unit tests:** 10 tests cover mark validation, total, average, grade boundaries and finding the top student (including a tie and an empty dictionary). All 10 pass.

    ..........
    ----------------------------------------------------------------------
    Ran 10 tests in 0.001s

    OK

**Sample run (valid input):**

    PS ...\assessment-03-python\src> python .\student_analyzer.py
    Enter the number of students: 5
    Enter the number of subjects: 2

    Student 1
    Enter student name: jairam
    Enter marks for subject 1 (0-100): 78
    Enter marks for subject 2 (0-100): 67

    Student 2
    Enter student name: Krishna
    Enter marks for subject 1 (0-100): 67
    Enter marks for subject 2 (0-100): 90

    Student 3
    Enter student name: ABC
    Enter marks for subject 1 (0-100): 89
    Enter marks for subject 2 (0-100): 87

    Student 4
    Enter student name: XYZ
    Enter marks for subject 1 (0-100): 100
    Enter marks for subject 2 (0-100): 92

    Student 5
    Enter student name: LMN
    Enter marks for subject 1 (0-100): 56
    Enter marks for subject 2 (0-100): 99

    ----- Student Performance Report -----
    Name              Total   Average   Grade
    jairam           145.00     72.50       C
    Krishna          157.00     78.50       B
    ABC              176.00     88.00       B
    XYZ              192.00     96.00       A
    LMN              155.00     77.50       B

    Highest-performing student(s): XYZ
    Average marks: 96.00

**Sample run (invalid input):**

    PS ...\assessment-03-python\src> python .\student_analyzer.py
    Enter the number of students: abc
    Invalid input. Please enter a whole number.
    Enter the number of students: 0
    Please enter a number greater than 0.
    Enter the number of students: 2
    Enter the number of subjects: Ravi1
    Invalid input. Please enter a whole number.
    Enter the number of subjects: 2

    Student 1
    Enter student name: Rave
    Enter marks for subject 1 (0-100): 150
    Marks must be between 0 and 100.
    Enter marks for subject 1 (0-100): -5
    Marks must be between 0 and 100.
    Enter marks for subject 1 (0-100): abc
    Invalid input. Please enter a number.
    Enter marks for subject 1 (0-100): 80
    Enter marks for subject 2 (0-100): 90

    Student 2
    Enter student name:
    Name cannot be empty.
    Enter student name: ravi
    Enter marks for subject 1 (0-100): 70
    Enter marks for subject 2 (0-100): 60

    ----- Student Performance Report -----
    Name              Total   Average   Grade
    Rave             170.00     85.00       B
    ravi             130.00     65.00       C

    Highest-performing student(s): Rave
    Average marks: 85.00

**Sample run (duplicate name):**

    PS ...\assessment-03-python\src> python .\student_analyzer.py
    Enter the number of students: 2
    Enter the number of subjects: 2

    Student 1
    Enter student name: ravi
    Enter marks for subject 1 (0-100): 34
    Enter marks for subject 2 (0-100): 45

    Student 2
    Enter student name: ravi
    This student is already added. Enter a different name.
    Enter student name: Anu
    Enter marks for subject 1 (0-100): 70
    Enter marks for subject 2 (0-100): 60

    ----- Student Performance Report -----
    Name              Total   Average   Grade
    ravi              79.00     39.50       F
    Anu              130.00     65.00       C

    Highest-performing student(s): Anu
    Average marks: 65.00

## References and limitations
- Python docs: `unittest`, `dict`, `try/except`.
- Every student must have the same number of subjects.
- Marks can be decimals (for example 85.5).
- If two students have the same highest average, both are shown.
- Names are case-sensitive, so "Ravi" and "ravi" are treated as different students.
- Names are not checked for digits or symbols, only for being empty or duplicate.
- The input and display functions are tested by running the program, not by unit tests.