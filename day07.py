import time
import sys
import math
import csv
from functools import lru_cache
from PIL import Image, ImageDraw
from z3 import Int, Solver, If, sat

sys.setrecursionlimit(100000)

import tools

DAY = 7
TEST_DATA = False

# -----------------------------------------------------------------------------------------

instructions = {}
instructions_list = []
point_locations = {}

def sym_max(vs):
  # https://stackoverflow.com/questions/68531787/z3py-symbolic-expressions-cannot-be-cast-to-concrete-boolean-values
  m = vs[0]
  for v in vs[1:]:
    m = If(v > m, v, m)
  return m

def sym_min(vs):
  # https://stackoverflow.com/questions/68531787/z3py-symbolic-expressions-cannot-be-cast-to-concrete-boolean-values
  m = vs[0]
  for v in vs[1:]:
    m = If(v < m, v, m)
  return m

class Instruction_At():
    def __init__(self, waypoint, location):
        self.waypoint = waypoint
        self.location = location

    def __eq__(self, value):
        if not isinstance(value, Instruction_At):
            return False

        return value.waypoint == self.waypoint and value.location == self.location

    def __str__(self):
        return f"{self.waypoint} is at {self.location[0]},{self.location[1]}"

    def __hash__(self):
        return hash(self.__str__)

    def get_waypoints(self):
        return [self.waypoint]

    def generate_constraints(self, wp_coords):
        wp_x, wp_y = wp_coords
        constraints = [wp_x == self.location[0], wp_y == self.location[1]]
        return constraints

    def reform(self, variable):
        return [self]

    def execute(self, visited=[]):
        return self.location

    @staticmethod
    def parse(str):
        # A is at 10606,13707

        split_str = str.split()
        waypoint = split_str[0]
        coordinates = split_str[3]
        x, y = coordinates.split(",")
        x = int(x)
        y = int(y)

        return Instruction_At(waypoint, (x,y))

class Instruction_Add():
    def __init__(self, waypoint, vector, from_waypoint):
        self.waypoint = waypoint
        self.vector = vector
        self.from_waypoint = from_waypoint

    def __str__(self):
        return f"{self.waypoint} is {self.vector[0]},{self.vector[1]} from {self.from_waypoint}"
    
    def __hash__(self):
        return hash(self.__str__)

    def __eq__(self, value):
        if not isinstance(value, Instruction_Add):
            return False

        return value.waypoint == self.waypoint and value.vector == self.vector and value.from_waypoint == self.from_waypoint

    def get_waypoints(self):
        return [self.waypoint, self.from_waypoint]

    def reform(self, variable):
        if variable == self.waypoint:
            return [self]

        return [Instruction_Add(self.from_waypoint, (-self.vector[0], -self.vector[1]), self.waypoint)]

    @lru_cache(maxsize=1024)
    def execute(self, visited=[]):
        visited = list(visited)
        visited.append(self)
        if self.from_waypoint not in point_locations:
            relevant_instructions = []
            for instruction in instructions_list:
                if self.from_waypoint in instruction.get_waypoints():
                    relevant_instructions.append(instruction)

            for instruction in relevant_instructions:
                reformed_instructions = instruction.reform(self.from_waypoint)
                found = False
                for reformed in reformed_instructions:
                    if reformed in visited:
                        continue

                    result = reformed.execute(tuple(visited))
                    if result != None:
                        point_locations[self.from_waypoint] = result
                        found = True
                        break

                if found:
                    break

            if not found:
                return None
        
        from_x, from_y = point_locations[self.from_waypoint]

        return (from_x+self.vector[0], from_y+self.vector[1])

    def generate_constraints(self, wp_coords, from_coords):
        wp_x, wp_y = wp_coords
        from_wp_x, from_wp_y = from_coords
        constraints = [wp_x==from_wp_x+self.vector[0], wp_y==from_wp_y+self.vector[1]]
        return constraints

    @staticmethod
    def parse(str):
        # B is +17,-161 from A

        split_str = str.split()
        waypoint = split_str[0]
        from_waypoint = split_str[4]
        coordinates = split_str[2]
        x, y = coordinates.split(",")
        x = int(x)
        y = int(y)

        return Instruction_Add(waypoint, (x,y), from_waypoint)

class Instruction_Between():
    def __init__(self, waypoint, reference1, reference2):
        self.waypoint = waypoint
        self.reference1 = reference1
        self.reference2 = reference2

    def __str__(self):
        return f"{self.waypoint} is between {self.reference1} and {self.reference2}"
    
    def __hash__(self):
        return hash(self.__str__)

    def __eq__(self, value):
        if not isinstance(value, Instruction_Between):
            return False

        return value.waypoint == self.waypoint and value.reference1 == self.reference1 and value.reference2 == self.reference2

    def get_waypoints(self):
        return [self.waypoint, self.reference1, self.reference2]

    def generate_constraints(self, wp_coords, reference1_coords, reference2_coords):
        wp_x, wp_y = wp_coords
        r1_x, r1_y = reference1_coords
        r2_x, r2_y = reference2_coords

        middle_x = sym_min((r1_x, r2_x)) + abs(r1_x - r2_x)/2
        middle_y = sym_min((r1_y, r2_y)) + abs(r1_y - r2_y)/2

        constraints = [wp_x==middle_x, wp_y==middle_y]
        return constraints

    def reform(self, variable):
        if variable == self.waypoint:
            return [self]

        other_variable = self.reference1 if variable == self.reference2 else self.reference2

        possible_reforms = []
        for anchor in [self.waypoint, other_variable]:
            other_anchor = self.waypoint if anchor == other_variable else other_variable

            self_coords = find_coordinates(anchor)
            if self_coords == None:
                continue
            self_x, self_y = self_coords

            other_coords = find_coordinates(other_anchor)
            if other_coords == None:
                continue
            other_x, other_y = other_coords

            x = other_x - self_x
            y = other_y - self_y

            possible_reforms.append(Instruction_Add(variable, (-x, -y), self.waypoint))

        return possible_reforms

    @lru_cache(maxsize=1024)
    def execute(self, visited=[]):
        visited = list(visited)
        visited.append(self)
        #if self.reference1 not in points or self.reference2 not in points:
        #    return None
        if self.reference1 not in point_locations:
            relevant_instructions = []
            for instruction in instructions_list:
                if self.reference1 in instruction.get_waypoints():
                    relevant_instructions.append(instruction)
        
            for instruction in relevant_instructions:
                reformed_instructions = instruction.reform(self.reference1)
                found = False
                for reformed in reformed_instructions:
                    if reformed in visited:
                        continue

                    result = reformed.execute(tuple(visited))
                    if result != None:
                        point_locations[self.reference1] = result
                        found = True
                        break
        
                if found:
                    break
        
            if not found:
                return None

        if self.reference2 not in point_locations:
            relevant_instructions = []
            for instruction in instructions_list:
                if self.reference2 in instruction.get_waypoints():
                    relevant_instructions.append(instruction)
                
            for instruction in relevant_instructions:
                reformed_instructions = instruction.reform(self.reference2)
                found = False
                for reformed in reformed_instructions:
                    if reformed in visited:
                        continue

                    result = reformed.execute(tuple(visited))
                    if result != None:
                        point_locations[self.reference2] = result
                        found = True
                        break
                
                if found:
                    break
                
            if not found:
                return None

        r1_x, r1_y = point_locations[self.reference1]
        r2_x, r2_y = point_locations[self.reference2]
        middle_x = min((r1_x, r2_x)) + abs(r1_x - r2_x)/2
        middle_y = min((r1_y, r2_y)) + abs(r1_y - r2_y)/2

        return (middle_x, middle_y)

    @staticmethod
    def parse(str):
        # D is between E and B

        split_str = str.split()
        waypoint = split_str[0]
        reference1 = split_str[3]
        reference2 = split_str[5]

        return Instruction_Between(waypoint, reference1, reference2)

def process_data(data):
    global instructions, instructions_list


    for line in data:
        instruction = None
        if "at" in line:
            instruction = Instruction_At.parse(line)
        elif "from" in line:
            instruction = Instruction_Add.parse(line)
        elif "between" in line:
            instruction = Instruction_Between.parse(line)
        else:
            print(line)
            continue

        instructions_list.append(instruction)
        instructions[instruction.waypoint] = instruction

    return instructions, instructions_list

def find_coordinates(waypoint):
    if waypoint in point_locations:
        return point_locations[waypoint]
    
    if waypoint not in instructions:
        return None
    instruction = instructions[waypoint]

    if isinstance(instruction, Instruction_At):
        return instruction.location

    elif isinstance(instruction, Instruction_Add):
        reference_waypoint = find_coordinates(instruction.from_waypoint)
        if reference_waypoint == None:
            return None
        return (reference_waypoint[0]+instruction.vector[0], reference_waypoint[1]+instruction.vector[1])

    elif isinstance(instruction, Instruction_Between):
        reference1 = find_coordinates(instruction.reference1)
        if reference1 == None:
            return None
        reference2 = find_coordinates(instruction.reference2)
        if reference2 == None:
            return None
        middle_x = int(min(reference1[0], reference2[0]) + abs(reference1[0] - reference2[0])/2)
        middle_y = int(min(reference1[1], reference2[1]) + abs(reference1[1] - reference2[1])/2)

        return (middle_x, middle_y)

def part1(data):
    instructions, _ = data
    return data, find_coordinates("SHOVEL")

def part2(data, data1):
    global point_locations

    unknown_points = set()
    for instruction in instructions_list:
        for point in instruction.get_waypoints():
            unknown_points.add(point)

    while "X" in unknown_points:
        print(len(unknown_points))
        for point in unknown_points.copy():
            location = find_coordinates(point)
            if location != None:
                point_locations[point] = location
                unknown_points.remove(point)
                continue

            relevant_instructions = []
            for instruction in instructions_list:
                if point in instruction.get_waypoints():
                    relevant_instructions.append(instruction)

            for relevant_instruction in relevant_instructions:
                reformed_instructions = relevant_instruction.reform(point)

                found_loc = False
                for reformed in reformed_instructions:
                    location = reformed.execute()
                    if location != None:
                        point_locations[point] = location
                        unknown_points.remove(point)
                        found_loc = True
                        break
                if found_loc:
                    break

    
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
