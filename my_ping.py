"""
A simple implementation of the ping command using ICMP Echo Requests.

Author: Atharva Dhupkar (ad6258)
"""

import argparse
import os
import socket
import struct
import sys
import time
import select

def calculate_checksum(data):
    """
    Calculate the checksum of the given data.
    Args:
        data (bytes): The data to calculate the checksum for.
    Returns:
        int: The calculated checksum.
    """
    checksum = 0
    count_to = (len(data) // 2) * 2
    
    for i in range(0, count_to, 2):
        this_val = data[i + 1] * 256 + data[i]
        checksum = checksum + this_val
        checksum = checksum & 0xffffffff
    
    if count_to < len(data):
        checksum = checksum + data[len(data) - 1]
        checksum = checksum & 0xffffffff
    
    checksum = (checksum >> 16) + (checksum & 0xffff)
    checksum = checksum + (checksum >> 16)
    answer = ~checksum
    answer = answer & 0xffff
    answer = answer >> 8 | (answer << 8 & 0xff00)
    
    return answer


def create_icmp_packet(packet_id, sequence, data_size):
    """
    Create an ICMP Echo Request packet.
    Args:
        packet_id (int): Identifier for the packet
        sequence (int): Sequence number
        data_size (int): Size of the data payload
    Returns:
        bytes: The constructed ICMP packet
    """
    icmp_type = 8
    icmp_code = 0
    icmp_checksum = 0
    
    header = struct.pack('!BBHHH', icmp_type, icmp_code, icmp_checksum, 
                         packet_id, sequence)
    
    data = bytes([i & 0xff for i in range(data_size)])
    
    icmp_checksum = calculate_checksum(header + data)
    
    header = struct.pack('!BBHHH', icmp_type, icmp_code, icmp_checksum,
                         packet_id, sequence)
    
    return header + data


def parse_icmp(packet):
    """
    Parse ICMP header
    Args:
        data (bytes): The ICMP packet data.
    Returns:
        str: The formatted ICMP header information.
    """
    if len(packet) < 20:
        return None

    ip_header_length = (packet[0] & 0x0F) * 4
    
    icmp_data = packet[ip_header_length:]
    
    if len(icmp_data) < 8:
        return None
    
    try:
        icmp_type, code, checksum, identifier, sequence = struct.unpack('!BBHHH', icmp_data[:8])
        return icmp_type, code, identifier, sequence
    except struct.error:
        return None



def my_ping(destination, count=None, interval=1.0, packet_size=56, timeout=None):
    """
    Send ICMP Echo Request packets to a specified destination.
    Args:
        destination (str): The destination host (IP or hostname).
        count (int, optional): Number of packets to send. If None, send indefinitely.
        interval (float, optional): Interval in seconds between packets. Default is 1 second.
        packet_size (int, optional): Size of the ICMP payload in bytes. Default is 56 bytes.
        timeout (float, optional): Timeout in seconds before ping exits. If None, run indefinitely.
    """
    try:
        dest_addr = socket.gethostbyname(destination)
    except socket.gaierror:
        print(f"ping: cannot resolve {destination}: Unknown host")
        return
    
    try:
        icmp_socket = socket.socket(socket.AF_INET, socket.SOCK_RAW, 
                                     socket.IPPROTO_ICMP)
    except PermissionError:
        print("Error: This program requires root/administrator privileges")
        print("Run with sudo on Linux/Mac or as Administrator on Windows")
        sys.exit(1)
    
    packet_id = os.getpid() & 0xFFFF
    
    print(f"PING {destination} ({dest_addr}) {packet_size}({packet_size + 8}) bytes of data.")
    
    sent_count = 0
    received_count = 0
    min_rtt = float('inf')
    max_rtt = 0
    total_rtt = 0
    start_time = time.time()
    
    try:
        sequence = 0
        while True:
            if count is not None and sent_count >= count:
                break
            
            if timeout is not None and (time.time() - start_time) >= timeout:
                break
            
            packet = create_icmp_packet(packet_id, sequence, packet_size)
            send_time = time.time()
            icmp_socket.sendto(packet, (dest_addr, 0))
            sent_count += 1
            
            ready = select.select([icmp_socket], [], [], 5)
            
            if ready[0]:
                recv_packet, addr = icmp_socket.recvfrom(1024)
                recv_time = time.time()
                
                result = parse_icmp(recv_packet)
                
                if result:
                    icmp_type, icmp_code, icmp_id, icmp_seq = result
                    if icmp_type == 0 and icmp_id == packet_id and icmp_seq == sequence:
                        rtt = (recv_time - send_time) * 1000
                        received_count += 1
                        min_rtt = min(min_rtt, rtt)
                        max_rtt = max(max_rtt, rtt)
                        total_rtt += rtt

                        print(f"{len(recv_packet)-20} bytes from {dest_addr}: "
                              f"icmp_seq={sequence} ttl={(recv_packet[8])} "
                              f"time={rtt:.1f} ms")

            else:
                print(f"Request timeout for icmp_seq {sequence}")

            sequence += 1

            if count is None or sent_count < count:
                if timeout is None or (time.time() - start_time + interval) < timeout:
                    time.sleep(interval)
    
    except KeyboardInterrupt:
        print()
    
    finally:
        icmp_socket.close()
        print(f"\n--- {destination} ping statistics ---")
        loss_rate = ((sent_count - received_count) / sent_count * 100) if sent_count > 0 else 0
        print(f"{sent_count} packets transmitted, {received_count} received, "
              f"{loss_rate:.1f}% packet loss, time {int((time.time() - start_time) * 1000)}ms")
        
        if received_count > 0:
            avg_rtt = total_rtt / received_count
            print(f"rtt min/avg/max = {min_rtt:.3f}/{avg_rtt:.3f}/{max_rtt:.3f} ms")


def main():
    parser = argparse.ArgumentParser(
        description='Send ICMP Echo Request packets to network hosts',
        formatter_class=argparse.RawDescriptionHelpFormatter)
    
    parser.add_argument('destination', help='Destination host (IP or hostname)')
    parser.add_argument('-c', '--count', type=int, metavar='count',
                        help='Stop after sending count packets')
    parser.add_argument('-i', '--interval', type=float, metavar='wait',
                        default=1.0,
                        help='Wait interval seconds between packets (default: 1)')
    parser.add_argument('-s', '--size', type=int, metavar='packetsize',
                        default=56,
                        help='Number of data bytes to send (default: 56)')
    parser.add_argument('-t', '--timeout', type=float, metavar='timeout',
                        help='Timeout in seconds before ping exits')
    
    args = parser.parse_args()
    
    my_ping(args.destination, count=args.count, interval=args.interval,
         packet_size=args.size, timeout=args.timeout)

if __name__ == '__main__':
    main()