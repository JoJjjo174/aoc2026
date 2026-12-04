import time
import sys
import math
import csv
from functools import lru_cache
import textwrap


import tools

DAY = 4
TEST_DATA = False

# -----------------------------------------------------------------------------------------

def process_data(data):
    return data

def part1(data):
    total_instructions = 0
    for line in data:
        for part_length in range(len(line)):
            part_length+=1
            split_pieces = textwrap.wrap(line, part_length)
            if len(split_pieces[-1]) != part_length:
                corrected = split_pieces[-1].ljust(part_length).replace(" ","?")
                split_pieces[-1] = corrected

            colours = ["?"]*len(split_pieces[0])
            success = True
            for piece in split_pieces:
                for i in range(part_length):
                    if colours[i] == "?":
                        colours[i] = piece[i]
                        continue
                    if piece[i] == "?":
                        continue
                    if piece[i] == colours[i]:
                        continue
                    success = False

                if success == False:
                    break

            if success:
                total_instructions+=part_length
                break

    return data, total_instructions

def part2(data, data1):
    long_data = "".join(data)
    _, result = part1([long_data,])
    return result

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
