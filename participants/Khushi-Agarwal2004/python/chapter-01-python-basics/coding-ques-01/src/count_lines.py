import os
import sys


def count_lines(filename):
    """Return the number of lines in filename, or None if it does not exist."""
    try:
        with open(filename, 'r') as file:
            line_count = 0
            for line in file:
                line_count += 1
        return line_count
    except FileNotFoundError:
        return None


if __name__ == "__main__":
    # Use the path given on the command line, otherwise the sample.txt that
    # sits next to this script (works from any directory and on any OS).
    default_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample.txt")
    path = sys.argv[1] if len(sys.argv) > 1 else default_file
    result = count_lines(path)
    if result is None:
        print('Error: File does not exist')
    else:
        print(f'Number of lines: {result}')
