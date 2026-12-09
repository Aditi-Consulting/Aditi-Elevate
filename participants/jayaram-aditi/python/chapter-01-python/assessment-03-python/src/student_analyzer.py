def is_valid_mark(mark):
    # marks must be from 0 to 100, both included
    return 0 <= mark <= 100


def calculate_total(marks):
    return sum(marks)


def calculate_average(marks):
    # avoid dividing by zero for an empty list
    if len(marks) == 0:
        return 0
    return sum(marks) / len(marks)


def assign_grade(average):
    if average >= 90:
        return "A"
    elif average >= 75:
        return "B"
    elif average >= 60:
        return "C"
    elif average >= 40:
        return "D"
    else:
        return "F"


def find_top_students(students):
    # returns a list because more than one student can share the top average
    if len(students) == 0:
        return []

    best_average = 0
    for marks in students.values():
        avg = calculate_average(marks)
        if avg > best_average:
            best_average = avg

    top_students = []
    for name, marks in students.items():
        if calculate_average(marks) == best_average:
            top_students.append(name)
    return top_students


def get_positive_number(prompt):
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a whole number.")
            continue

        if value > 0:
            return value
        print("Please enter a number greater than 0.")


def get_student_name(prompt, students):
    while True:
        name = input(prompt).strip()
        if name == "":
            print("Name cannot be empty.")
        elif name in students:
            print("This student is already added. Enter a different name.")
        else:
            return name


def get_mark(prompt):
    while True:
        try:
            mark = float(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a number.")
            continue

        if is_valid_mark(mark):
            return mark
        print("Marks must be between 0 and 100.")


def display_report(students):
    print("\n----- Student Performance Report -----")
    print(f"{'Name':<15}{'Total':>8}{'Average':>10}{'Grade':>8}")

    for name, marks in students.items():
        total = calculate_total(marks)
        average = calculate_average(marks)
        grade = assign_grade(average)
        print(f"{name:<15}{total:>8.2f}{average:>10.2f}{grade:>8}")

    top_students = find_top_students(students)
    if len(top_students) == 0:
        return

    best_average = calculate_average(students[top_students[0]])
    print("\nHighest-performing student(s):", ", ".join(top_students))
    print(f"Average marks: {best_average:.2f}")


def main():
    students = {}

    number_of_students = get_positive_number("Enter the number of students: ")
    number_of_subjects = get_positive_number("Enter the number of subjects: ")

    for i in range(number_of_students):
        print(f"\nStudent {i + 1}")
        name = get_student_name("Enter student name: ", students)

        marks = []
        for subject in range(1, number_of_subjects + 1):
            mark = get_mark(f"Enter marks for subject {subject} (0-100): ")
            marks.append(mark)

        students[name] = marks

    display_report(students)


if __name__ == "__main__":
    main()