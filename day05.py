import time
import sys
import math
import csv
from functools import lru_cache
import sys

import tools

sys.setrecursionlimit(10000)

DAY = 5
TEST_DATA = False

# -----------------------------------------------------------------------------------------

class Number():
    def __init__(self, value):
        self.number = value

    def append(self, value):
        if self.number == 0:
            self.number = int(value)
            return
        
        self.number = int(str(self.number)+value)

    def mul(self, value):
        self.number *= value

    def div(self, value):
        self.number = math.floor(self.number / value)

    def rep(self, match, replace):
        self.number = int(str(self.number).replace(match, replace))

    def oct(self):
        self.number = int(oct(self.number)[2:])

    def back(self):
        if len(str(self.number)) == 1:
            self.number = 0
            return

        self.number = int(str(self.number)[:-1])

    def apply_instruction(self, instruction):
        instruction = instruction[1:-1]

        if instruction.startswith("*"):
            self.mul(int(instruction[1:]))

        elif instruction.startswith("/"):
            self.div(int(instruction[1:]))

        elif "->" in instruction:
            split = instruction.split("->")
            self.rep(split[0], split[1])

        elif instruction == "oct":
            self.oct()

        elif instruction == "bksp":
            self.back()

        else:
            self.append(instruction)

def process_data(data):
    return data[0].split()

def part1(data):
    found_values = set()

    def iterate(depth_remaining, number:Number):
        found_values.add(number.number)
        if depth_remaining == 0:
            return
    
        for instruction in data:
            number_copy = Number(number.number)
            number_copy.apply_instruction(instruction)
            iterate(depth_remaining-1, number_copy)
    
    init_number = Number(0)
    iterate(3, init_number)
    
    return data, sum(found_values)

def part2(data, data1):
    found_values = set()

    def iterate(number:Number):
        found_values.add(number.number)
        
        for instruction in data:
            number_copy = Number(number.number)
            number_copy.apply_instruction(instruction)
            if number_copy.number > 9999 or number_copy.number in found_values:
                continue
            iterate(number_copy)
        
    init_number = Number(0)
    iterate(init_number)

    return sum(found_values)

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
