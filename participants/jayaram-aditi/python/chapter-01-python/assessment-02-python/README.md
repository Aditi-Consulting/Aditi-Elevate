# Assessment 02 – Count Vowels

## Participant
Name: Jayaramakrishna Medisetti
GitHub username: jayaram-aditi

## Assessment
Learning area: Python
Chapter: 01 – Python
Assessment: 02 – Count vowels in a string

## Objective
Write a Python function named `count_vowels(text)` that returns the number of vowels in a string. The function should handle both uppercase and lowercase letters.

## Approach
The program asks the user for a string with `input()` and passes it to the function `count_vowels(text)`. The function loops through each character of the text and checks whether it is in the string "aeiouAEIOU". Each match adds 1 to a counter, which is returned and printed. Including both uppercase and lowercase vowels in that string handles both cases without converting the text.

## Setup
- Python version: 3.14.3
- Dependencies: None (standard library only)
- Configuration/environment variables: None

## How to run
From the `src` folder of this assessment:

    python .\count_vowels.py

Enter a string when prompted. The program prints the number of vowels.

## Validation and results
I ran the program with different inputs:

| Input | Output |
|---|---|
| Hello | Number of vowels: 2 |
| hyyyy | Number of vowels: 0 |

Example run:

    PS ...\assessment-02-python\src> python .\count_vowels.py
    Enter a string: Hello
    Number of vowels: 2

    PS ...\assessment-02-python\src> python .\count_vowels.py
    Enter a string: hyyyy
    Number of vowels: 0

## References and limitations
- Only the letters a, e, i, o, u (uppercase and lowercase) are counted as vowels. The letter "y" is not counted.
- Spaces, numbers and symbols are ignored.
- An empty input returns 0.