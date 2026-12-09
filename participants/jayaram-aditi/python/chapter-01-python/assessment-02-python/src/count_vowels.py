
def count_vowels(text):
    count = 0
    for letter in text:
        if letter in "aeiouAEIOU":
            count += 1
    return count


user_text = input("Enter a string: ")
result = count_vowels(user_text)
print("Number of vowels:", result)