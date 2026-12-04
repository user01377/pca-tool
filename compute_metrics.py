#!/bin/python

import re

def compute(data, node_num: int = 1, node_sum: int = None, output_filename="compute_metrics_output.csv"):
    print("called compute function in compute_metrics.py")
    # simple example: compute count, mean, min, max

    if node_sum is not None:
        node_sum = node_sum

    if isinstance(data, str):
        parsed_packets = []
        with open(data, "r") as f:
            for line in f:
                pass
        data = parsed_packets

    requests_sent = 0
    requests_received = 0
    replies_sent = 0
    replies_received = 0

    req_bytes_sent = 0
    req_bytes_received = 0
    req_data_sent = 0
    req_data_received = 0

    rtt_list = []
    reply_delay = []
    hop_counts = []

    requests_map = {}
    recieved_requests_map = {}

    node_ips = {1: "192.168.100.1", 2: "192.168.100.2",
                3: "192.168.100.1", 4: "192.168.100.2"}
    node_ip = node_ips.get(node_num, "192.168.100.1")

    for pkt in data:
        info = pkt["Info"]
        src = pkt["Source"]
        dst = pkt["Destination"]
        time = float(pkt["Time"])
        length = int(pkt["Length"])

        payload = length - 42

        found = re.search(r"id=(0x[0-9a-fA-F]+),\s*seq=(\d+)/", info)
        if not found:
            continue
        pkt_id, seq = found.group(1), found.group(2)

        if info.startswith("Echo (ping) request"):
            key = (src, dst, pkt_id, seq)

            if src == node_ip:
                requests_sent += 1
                req_bytes_sent += length
                req_data_sent += payload
                requests_map.setdefault(key, []).append(time)

            elif dst == node_ip:
                requests_received += 1
                req_bytes_received += length
                req_data_received += payload
                recieved_requests_map.setdefault(key, []).append(time)

        elif info.startswith("Echo (ping) reply"):
            key = (dst, src, pkt_id, seq)
            if dst == node_ip:
                replies_received += 1
                times = requests_map.get(key, [])
                for t in times:
                    if t <= time:
                        times.remove(t)
                        rtt_list.append(time - t)
                        break

            elif src == node_ip:
                replies_sent += 1
                times = recieved_requests_map.get(key, [])
                for t in times:
                    if t <= time:
                        times.remove(t)
                        reply_delay.append(
                            (time - t) * 1_000_000)   # microseconds
                        break

    total_rtt = sum(rtt_list)
    avg_rtt = (total_rtt / len(rtt_list)) * 1000 if rtt_list else 0.0
    throughput = (req_bytes_sent / total_rtt) / 1000 if total_rtt else 0.0
    goodput = (req_data_sent / total_rtt) / 1000 if total_rtt else 0.0
    avg_reply_delay = sum(reply_delay) / \
        len(reply_delay) if reply_delay else 0.0

    results = [
        (node_num, "Size", "Requests Sent", requests_sent),
        (node_num, "Size", "Requests Received", requests_received),
        (node_num, "Size", "Replies Sent", replies_sent),
        (node_num, "Size", "Replies Received", replies_received),
        (node_num, "Size", "Request Bytes Sent", req_bytes_sent),
        (node_num, "Size", "Request Bytes Received", req_bytes_received),
        (node_num, "Size", "Request Data Sent", req_data_sent),
        (node_num, "Size", "Request Data Received", req_data_received),
        (node_num, "Time", "Average RTT (ms)", round(avg_rtt, 2)),
        (node_num, "Time", "Request Throughput (kB/sec)", round(throughput, 1)),
        (node_num, "Time", "Request Goodput (kB/sec)", round(goodput, 1)),
        (node_num, "Time", "Average Reply Delay (us)", round(avg_reply_delay, 2)),
    ]

    file_mode = "w" if node_num == 1 else "a"
    with open("compute_metrics_output.csv", file_mode) as f:
        if node_num == 1:
            f.write("Node,Category,Metric,Value\n")
        for row in results:
            f.write(f"{row[0]},{row[1]},{row[2]},{row[3]}\n")
    return results


if __name__ == "__main__":
    print("running test code")
    test_data = [
        {"No.": "1", "Time": "0.000000", "Source": "192.168.100.1", "Destination": "192.168.200.1",
         "Protocol": "ICMP", "Length": "74",
         "Info": "Echo (ping) request id=0x0001, seq=14/3584, ttl=128 (reply in 2)"},
        {"No.": "2", "Time": "0.003678", "Source": "192.168.200.1", "Destination": "192.168.100.1",
         "Protocol": "ICMP", "Length": "74",
         "Info": "Echo (ping) reply id=0x0001, seq=14/3584, ttl=126 (request in 1)"},
    ]
    results = compute(test_data, 1)
    for row in results:
        print(row)
    values = {metric: value for _, _, metric, value in results}
    assert values["Requests Sent"] == 1 and values["Request Data Sent"] == 32
    assert values["Average RTT (ms)"] == 3.68
