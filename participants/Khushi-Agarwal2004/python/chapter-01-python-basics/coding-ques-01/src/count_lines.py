def count_lines(filename):
    try:
        with open(filename,'r') as file:
            line_count=0
            for line in file:
                line_count+=1
        print(f'Number of lines:{line_count}')
 
    except FileNotFoundError:
        print('Error:File does not exist')
 
count_lines(r".\sample.txt")