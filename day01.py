import time
import sys
import math
import csv
from functools import lru_cache

import tools

DAY = 1
TEST_DATA = False

# -----------------------------------------------------------------------------------------

def process_data(data):
    data = [int(line) for line in data]
    return data

def part1(data):
    parts = {}

    for part in data:
        if part in parts:
            parts[part] += 1

        else:
            parts[part] = 1

    parts_list = list(parts.items())
    sorted_list = sorted(parts_list, key=lambda x: -x[1])

    return sorted_list[0][0] * sorted_list[1][0] * sorted_list[2][0]

def part2(data):
    parts = {}
    
    for part in data:
        if part in parts:
            parts[part] += 1
    
        else:
            parts[part] = 1
    
    parts_list = list(parts.items())
    sorted_list = sorted(parts_list, key=lambda x: -x[1])
    
    return sorted_list[-1][0] * sorted_list[-2][0] * sorted_list[-3][0]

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

    print(f"First part result: {part1(data)}")

    mid = time.perf_counter()
    
    print(f"Second part result: {part2(data)}")

    end = time.perf_counter()

    print("----------")
    print(f"Preparation: {tools.format_time(start-preparation_start)}")
    print(f"Part 1: {tools.format_time(mid-start)}")
    print(f"Part 2: {tools.format_time(end-mid)}")
    print(f"Total: {tools.format_time(end-preparation_start)}")
