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
See src/count_lines.py. count_lines(filename) returns the number of lines (or None if the file is missing). When run as a script it counts the file given as an argument, or the sample.txt located next to the script.

Sample Input (sample.txt)
Khushi 
Hi
Hello
What's Up

Bye

Run the following command (from any directory):
python src/count_lines.py

Or count another file:
python src/count_lines.py path/to/file.txt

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