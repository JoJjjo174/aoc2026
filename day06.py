import time
import sys
import math
import csv
from functools import lru_cache
import networkx as nx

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
    nodes = data[0].copy()
    edges = data[1].copy()

    while True:
        nodes_copy = nodes.copy()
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
    nodes = data[0]
    edges = data[1]

    pos1 = (47, 30)
    pos2 = (29, 59)
    pos3 = (56, 35)

    tpos1 = (11,20)
    tpos2 = (10,22)
    tpos3 = (12,20)

    anchors = [(1, pos1), (2, pos2), (3, pos3)]

    g = nx.Graph()
    g.add_nodes_from(nodes)
    g.add_edges_from(edges)

    def calculate_possible_coordinates(light_id):
        distances = nx.single_source_dijkstra_path_length(g, source=light_id)

        possible_coordinates = []
        for anchor in anchors:
            pos = anchor[1]
            anchor_id = anchor[0]

            new_possible_coordinates = []
            for j in range(distances[anchor_id]+1):
                dx = distances[anchor_id] - j
                dy = j
                new_possible_coordinates.append((pos[0]+dx, pos[1]+dy))
                new_possible_coordinates.append((pos[0]+dx, pos[1]-dy))
                new_possible_coordinates.append((pos[0]-dx, pos[1]+dy))
                new_possible_coordinates.append((pos[0]-dx, pos[1]-dy))

            if len(possible_coordinates) == 0:
                possible_coordinates = new_possible_coordinates

            else:
                for coord in possible_coordinates.copy():
                    if coord not in new_possible_coordinates:
                        possible_coordinates.remove(coord)

                if len(possible_coordinates) == 1:
                    return possible_coordinates

        return possible_coordinates

    # mehr zufällige bezugspunkte berechnen weil 3 nicht ausrecichen
    for i in range(3,100):
        coords = calculate_possible_coordinates(i)
        if len(coords) == 1:
            anchors.append((i, coords[0]))

    # not 40,38
    return calculate_possible_coordinates(2026)[0]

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
