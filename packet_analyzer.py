#!/bin/python

from filter_packets import *
from packet_parser import *
from compute_metrics import *

# imports here only for random data, remove in your code
import random
import string

def main():
    # all_data = [random.choices(string.ascii_uppercase, k=15) for _ in range(4)]

    # for data in all_data:
    #     print(f"Processing {data}")
    #     data_filtered = filter(data)
    #     # print(f"{data_filtered=}")
    #     data_parsed = parse(data_filtered)
    #     # print(f"{data_parsed=}")
    #     data_computed = compute(data_parsed)
    #     # print(f"{data_computed=}")
    #     print(f"Results of processing {sorted(data)}:")
    #     print(f"{data_computed}")
    #     print()

    print("Starting Packet Capture Analysis Pipeline...\n")

    for node_num in range(1, 5):
        raw_filename = f"./Captures/Node{node_num}.txt"
        filtered_filename = f"Node{node_num}_filtered.txt"
        
        print(f"--- Processing Node {node_num} ---")
        
        print(f"Filtering {raw_filename} -> {filtered_filename}")
        filter(raw_filename)
        
        print(f"Parsing {filtered_filename}...")
        data_parsed = parse(filtered_filename)

        print(f"Computing metrics for Node {node_num}...")
        data_computed = compute(data_parsed, node_num=node_num)
        
        print(f"Node {node_num} complete. Computed {len(data_computed)} metrics.\n")

    print("Pipeline complete! All results saved to compute_metrics_output.csv.")
if __name__ == "__main__":
    main()
