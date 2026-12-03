import time
import sys
import math
import csv
from functools import lru_cache

import tools

DAY = 3
TEST_DATA = False

# -----------------------------------------------------------------------------------------

def process_data(data):
    field = []

    for line in data:
        row = []
        for char in line:
            row.append(1 if char == "#" else 0)
        field.append(row)

    return field

def part1(data):
    found_squares = {}

    found_squares_amount = 0
    for x in range(len(data)):
        for y in range(len(data[0])):
            for x2 in range(len(data)):
                for y2 in range(len(data[0])):
                    if data[x][y] != 1 or data [x2][y2] != 1 or x == x2 or y == y2:
                        continue

                    left_upper = (min(x,x2), min(y,y2))
                    right_down = (max(x,x2), max(y,y2))

                    if abs(x-x2) == abs(y-y2) and data[x][y2] == 1 and data[x2][y] == 1:
                        if left_upper in found_squares:
                            if right_down in found_squares[left_upper]:
                                continue

                            found_squares[left_upper].append(right_down)
                            found_squares_amount += 1

                        else:
                            found_squares[left_upper] = [right_down]
                            found_squares_amount += 1

    return data, found_squares_amount



def part2(data, data1):
    return None

# -----------------------------------------------------------------------------------------

if __name__ == "__main__":
    if not tools.download_input(DAY):
        sys.exit()

    print("----------")

    preparation_start = time.perf_counter()

    data = []
    with open(f"inputs/{'test' if TEST_DATA else ''}{DAY}.txt", "r") as input_file:
        for line in input_file.readlines():
            data.append(line.rstrip())
    data = process_data(data)

    start = time.perf_counter()

    data1, result1 = part1(data)
    print(f"First part result: {result1}")

    mid = time.perf_counter()
    
    print(f"Second part result: {part2(data, data1)}")

    end = time.perf_counter()

    print("----------")
    print(f"Preparation: {tools.format_time(start-preparation_start)}")
    print(f"Part 1: {tools.format_time(mid-start)}")
    print(f"Part 2: {tools.format_time(end-mid)}")
    print(f"Total: {tools.format_time(end-preparation_start)}")
