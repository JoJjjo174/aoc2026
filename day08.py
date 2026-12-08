import time
import sys
import math
import csv
from functools import lru_cache

import tools

DAY = 8
TEST_DATA = False

# -----------------------------------------------------------------------------------------

def process_data(data):
    seed = data[0][6:]
    start = int(data[1][16:])
    length = int(data[2][17:])
    return seed, start, length

def part1(data):
    seed, start, length = data

    pattern = seed
    n = 1
    while len(pattern) < start+length:
        slice = pattern[n-1:2*n-1]
        reversed = slice[::-1]
        pattern += reversed
        n += 1

    return data, pattern[start-1:start+length-1]

def part2(data, data1):
    seed, start, length = data
    start += 100000000000000

    n = 1
    pattern_length = len(seed)
    while pattern_length < start+length:
        pattern_length += n
        n += 1

    n -= 1
    relevant_part = part1((seed, n, n))[1]
    reversed_relevant_part = relevant_part[::-1]
    offset = pattern_length-n

    return reversed_relevant_part[start-1-offset:start+length-1-offset]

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
