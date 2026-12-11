import time
import sys
import math
import csv
from functools import lru_cache

import tools

DAY = 11
TEST_DATA = False

# -----------------------------------------------------------------------------------------

class BiggerRestriction():
    def __init__(self, factor):
        self.factor = factor

    def allowed(self, value):
        return value > self.factor

class SmallerRestriction():
    def __init__(self, factor):
        self.factor = factor

    def allowed(self, value):
        return value < self.factor

class AddInstruction():
    def __init__(self, factor, restriction=None):
        self.factor = factor
        self.restriction = restriction

    def get_possible_inputs(self, expected_output):
        required_input = expected_output - self.factor
        if self.restriction == None:
            return [required_input]

        possible_inputs = []

        if self.restriction.allowed(required_input):
            possible_inputs.append(required_input)

        if not self.restriction.allowed(expected_output):
            possible_inputs.append(expected_output)

        return possible_inputs

class SubtractInstruction():
    def __init__(self, factor, restriction=None):
        self.factor = factor
        self.restriction = restriction

    def get_possible_inputs(self, expected_output):
        required_input = self.factor - expected_output
        if self.restriction == None:
            return [required_input]

        possible_inputs = []

        if self.restriction.allowed(required_input):
            possible_inputs.append(required_input)

        if not self.restriction.allowed(expected_output):
            possible_inputs.append(expected_output)

        return possible_inputs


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
    data.reverse()

    instructions_reversed = []
    for line in data:
        split_line = line.split()

        if "+" in split_line:
            factor = int(split_line[4])
            instruction = AddInstruction(factor)
        else:
            factor = int(split_line[2])
            instruction = SubtractInstruction(factor)

        if ">" in split_line:
            factor = int(split_line[8])
            instruction.restriction = BiggerRestriction(factor)

        elif "<" in split_line:
            factor = int(split_line[8])
            instruction.restriction = SmallerRestriction(factor)

        instructions_reversed.append(instruction)

    numbers = set([2026])
    for i, instruction in enumerate(instructions_reversed):
        print(f"calculating layer {i+1}/{len(instructions_reversed)}, currently {len(numbers)} possible inputs", end="\r")

        new_numbers = set()

        for number in numbers:
            new_numbers.update(instruction.get_possible_inputs(number))

        numbers = new_numbers
    print()

    # mindestens 40100
    return len(numbers)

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
