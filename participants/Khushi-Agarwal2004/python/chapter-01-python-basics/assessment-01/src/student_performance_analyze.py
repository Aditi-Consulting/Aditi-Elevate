def validate_marks(mark):
    """
    Validates that marks are between 0 and 100.
    """
    if not isinstance(mark, (int, float)):
        raise ValueError("Marks must be a number.")
 
    if mark < 0 or mark > 100:
        raise ValueError("Marks must be between 0 and 100.")
 
    return mark
 
 
def calculate_results(marks):
    """
    Calculates total and average marks.
    """
    total = sum(marks)
    average = total / len(marks)
    return total, average
 
 
def assign_grade(average):
    """
    Assigns grade based on average marks.
    """
    if average >= 90:
        return "A+"
    elif average >= 80:
        return "A"
    elif average >= 70:
        return "B"
    elif average >= 60:
        return "C"
    elif average >= 50:
        return "D"
    else:
        return "F"
 
 
def get_highest_performer(students):
    """
    Returns the student record (dict) with the highest average.
    students is a list of records, so duplicate names are kept separate.
    """
    return max(students, key=lambda s: s["average"])
 
 
def main():
    students = []
 
    try:
        num_students = int(input("Enter number of students: "))
 
        for _ in range(num_students):
            name = input("\nEnter student name: ")
 
            marks = []
 
            for subject in range(1, 4):
                while True:
                    try:
                        mark = float(input(f"Enter marks for Subject {subject}: "))
                        validate_marks(mark)
                        marks.append(mark)
                        break
                    except ValueError as e:
                        print(f"Invalid input: {e}")
 
            total, average = calculate_results(marks)
            grade = assign_grade(average)
 
            students.append({
                "name": name,
                "marks": marks,
                "total": total,
                "average": average,
                "grade": grade
            })
 
        print("\n===== STUDENT PERFORMANCE REPORT =====")
 
        for details in students:
            print(f"\nStudent: {details['name']}")
            print(f"Marks: {details['marks']}")
            print(f"Total: {details['total']}")
            print(f"Average: {details['average']:.2f}")
            print(f"Grade: {details['grade']}")
 
        top_student = get_highest_performer(students)
 
        print("\n===== HIGHEST PERFORMER =====")
        print(f"Name: {top_student['name']}")
        print(f"Average Marks: {top_student['average']:.2f}")
 
    except ValueError:
        print("Please enter a valid number for student count.")
 
 
if __name__ == "__main__":
    main()