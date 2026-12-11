import time
import sys
import math
import csv
from functools import lru_cache

import tools

DAY = 11
TEST_DATA = False

# -----------------------------------------------------------------------------------------

def process_data(data):
    return data

def part1(data):
    accumulator = 2026

    for line in data:
        split_line = line.split()

        if ">" in split_line:
            min_value = int(split_line[8])
            if accumulator <= min_value:
                continue

        elif "<" in split_line:
            max_value = int(split_line[8])
            if accumulator >= max_value:
                continue

        if "+" in split_line:
            add_number = int(split_line[4])
            accumulator += add_number

        else:
            x = int(split_line[2])
            accumulator = x - accumulator

    return data, accumulator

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
