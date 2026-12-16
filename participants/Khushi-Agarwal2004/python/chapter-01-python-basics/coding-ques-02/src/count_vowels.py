def count_vowels(text):
    """Return the number of vowels (upper or lower case) in text."""
    vowels = "aeiouAEIOU"
    count = 0
    for ch in text:
        if ch in vowels:
            count += 1
    return count


if __name__ == "__main__":
    name = input('Enter a string:')
    print(f'Number of vowels:{count_vowels(name)}')
