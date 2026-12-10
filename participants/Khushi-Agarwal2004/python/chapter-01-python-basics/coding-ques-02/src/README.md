Python Vowel Counter

Project Description
This Python program takes a string input from the user, counts the total number of vowels present in the string, and displays the count. Both uppercase and lowercase vowels are considered during the counting process.

Project Structure
coding_ques_02/
│
├── src/
│   └── count_vowels.py
│
└── README.md

Source Code
def count_vowels(text):
    vowels = ['a', 'e', 'i', 'o', 'u',
              'A', 'E', 'I', 'O', 'U']
    count = 0
 
    for i in text:
        if i in vowels:
            count += 1
 
    print(f'Number of vowels: {count}')
 
 
name = input('Enter a string: ')
count_vowels(name)

Run the following command:
python count_vowels.py
Enter a string when prompted.
Enter a string: Hello World

Expected Output
Number of vowels: 3

The output is 3 because the string "Hello World" contains the vowels e, o, and o.

Test Cases
Input
Python
Output
Number of vowels: 1
Input
AEIOU
Output
Number of vowels: 5
Input
Programming
Output
Number of vowels: 3

Python Concepts Used
Functions
User Input (input())
Lists
String Traversal
Conditional Statements (if)
for Loop
Variables and Counters
Formatted String Literals (f-string)

Conclusion
This program demonstrates how to process user input, iterate through a string, and count specific characters using Python. It is a simple example of string manipulation, loops, and conditional statements in Python.