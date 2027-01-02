# Count the positive-integer sequences a_1..a_n with sum 12 whose left fold under
#   a o b = a - b  if a is odd and b is even, else a + b
# equals 0.
TOTAL = 12


def op(a, b):
    if a % 2 == 1 and b % 2 == 1:
        return a - b
    return a + b


def compositions(n):
    if n == 0:
        yield []
        return
    for first in range(1, n + 1):
        for rest in compositions(n - first):
            yield [first] + rest


count = 0
for seq in compositions(TOTAL):
    value = seq[0]
    for nxt in seq[1:]:
        value = op(value, nxt)
    if value == 0:
        count += 1

print("Final answer:", count)
