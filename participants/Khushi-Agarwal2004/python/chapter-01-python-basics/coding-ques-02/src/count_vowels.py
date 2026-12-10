def count_vowels(text):
    vowels=['a','e','i','o','u','A','E','I','O','U']
    count=0
    for i in text:
        if i in vowels:
            count+=1
    print(f'Number of vowels:{count}')

name=input('Enter a string:')
count_vowels(name)