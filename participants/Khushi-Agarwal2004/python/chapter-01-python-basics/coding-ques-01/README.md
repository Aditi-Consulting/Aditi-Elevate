Python File Line Counter

Project Description
This Python program reads a text file named sample.txt, counts the total number of lines in the file, and displays the count. It also handles the case where the specified file does not exist using exception handling.

Project Structure
coding_ques_01/
│
├── src/
│   ├── count_lines.py
│   └── sample.txt
│
└── README.md

Source Code
def count_lines(filename):
    try:
        with open(filename, 'r') as file:
            line_count = 0
            for line in file:
                line_count += 1
            print(f'Number of lines: {line_count}')
 
    except FileNotFoundError:
        print('Error: File does not exist')
 
count_lines(r".\sample.txt")

Sample Input (sample.txt)
Khushi 
Hi
Hello
What's Up

Bye

Run the following command:
python count_lines.py

Expected Output
Number of lines: 6
The output is 6 because the sample.txt file contains six lines.

Exception Handling
If the sample.txt file is missing or the file path is incorrect, the program displays:

Error: File does not exist

This is handled using the FileNotFoundError exception.

Python Concepts Used
File Handling
open() function
with statement
for loop
Variables and Counters
try-except block
FileNotFoundError
Formatted String Literals (f-string)

Conclusion
This program demonstrates how to read a text file, count the number of lines efficiently, and handle file-related errors using Python exception handling. It is a simple example of file handling and error management in Python.