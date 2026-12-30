def total_amount(numbers):
    return sum(numbers)

def average_amount(numbers):
    return total_amount(numbers)/len(numbers)

def maximum_amount(numbers):
    return max(numbers)

def transaction_above_average(numbers):
    average = average_amount(numbers)
    count = 0
    for i in numbers:
        if i > average:
            count += 1
    return count

a = []
if not a:
    print("List is empty")
else:
    print(total_amount(a))
    print(average_amount(a))
    print(maximum_amount(a))
    print(transaction_above_average(a))