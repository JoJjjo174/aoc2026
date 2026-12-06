import time
import sys
import math
import csv
from functools import lru_cache

import tools

DAY = 6
TEST_DATA = False

# -----------------------------------------------------------------------------------------

def process_data(data):
    nodes = set()
    edges = []

    for line in data:
        start_node, connecting = line.split("-")
        nodes.add(int(start_node))
        connecting = connecting.split(",")
        for con in connecting:
            nodes.add(int(con))
            smaller_node = min(int(start_node), int(con))
            bigger_node = max(int(start_node), int(con))
            edges.append((smaller_node,bigger_node))

    return nodes, edges

def part1(data):
    # not 1460
    # not 1099
    nodes = data[0]
    edges = data[1]

    while True:
        nodes_copy = nodes.copy()
        print(f"{len(nodes_copy)} remaining\r")
        outer_layer = []
        for node in nodes_copy:
            connections = 0
            for edge in edges:
                if node in edge:
                    connections+=1

            if connections < 3:
                outer_layer.append(node)
                

        edges_copy = edges.copy()
        for outer_node in outer_layer:
            nodes.remove(outer_node)
            for edge in edges_copy:
                if outer_node in edge:
                    edges.remove(edge)

        if len(nodes) == 1:
            break

    return data, list(nodes)[0]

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
