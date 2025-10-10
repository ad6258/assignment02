import socket
import struct
import time
import argparse
import sys
import select
import os
from my_ping import parse_icmp


def resolve_hostname(ip_addr):
    """
    Resolve IP address to hostname.
    
    Args:
        ip_addr (str): IP address to resolve
        
    Returns:
        str: Hostname or IP address if resolution fails
    """
    try:
        hostname = socket.gethostbyaddr(ip_addr)[0]
        return hostname
    except (socket.herror, socket.gaierror):
        return ip_addr


def my_traceroute(destination, max_hops=30, nqueries=3, numeric=False, 
               show_summary=False):
    """
    Trace the route to a destination host.
    
    Args:
        destination (str): Hostname or IP address
        max_hops (int): Maximum number of hops to probe
        nqueries (int): Number of queries per hop
        numeric (bool): Print addresses numerically only
        show_summary (bool): Show summary of unanswered probes
    """
    try:
        dest_addr = socket.gethostbyname(destination)
    except socket.gaierror:
        print(f"traceroute: cannot resolve {destination}: Unknown host")
        return
    
    # Create sockets
    try:
        udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, 
                                    socket.IPPROTO_UDP)
        icmp_socket = socket.socket(socket.AF_INET, socket.SOCK_RAW, 
                                     socket.IPPROTO_ICMP)
    except PermissionError:
        print("Error: This program requires root/administrator privileges")
        print("Run with sudo on Linux/Mac or as Administrator on Windows")
        sys.exit(1)
    
    icmp_socket.settimeout(5)
    
    dest_port = 33434
    
    print(f"traceroute to {destination} ({dest_addr}), {max_hops} hops max")
    
    summary = {} 
    reached_destination = False
    
    for ttl in range(1, max_hops + 1):
        udp_socket.setsockopt(socket.IPPROTO_IP, socket.IP_TTL, ttl)
        
        hop_results = []
        current_addr = None
        unanswered = 0
        
        for probe in range(nqueries):
            send_time = time.time()
            try:
                udp_socket.sendto(b'', (dest_addr, dest_port + probe))
            except socket.error as e:
                print(f"Error sending packet: {e}")
                continue
            
            try:
                ready = select.select([icmp_socket], [], [], 5)
                
                if ready[0]:
                    recv_packet, addr = icmp_socket.recvfrom(1024)
                    recv_time = time.time()
                    rtt = (recv_time - send_time) * 1000
                    
                    result = parse_icmp(recv_packet)
                    
                    if result:
                        icmp_type, icmp_code, icmp_id, icmp_seq = result
                        current_addr = addr[0]
                        hop_results.append((current_addr, rtt))
                        
                        # ICMP Type 11 = Time Exceeded (intermediate router)
                        # ICMP Type 3 = Destination Unreachable (reached destination)
                        if icmp_type == 3: 
                            reached_destination = True
                    else:
                        hop_results.append((None, None))
                        unanswered += 1
                else:
                    hop_results.append((None, None))
                    unanswered += 1
                    
            except socket.timeout:
                hop_results.append((None, None))
                unanswered += 1
            except Exception as e:
                hop_results.append((None, None))
                unanswered += 1
        
        summary[ttl] = unanswered
        
        if hop_results:
            responding_addr = None
            for addr, _ in hop_results:
                if addr:
                    responding_addr = addr
                    break
            
            if responding_addr:
                if numeric:
                    addr_display = responding_addr
                else:
                    hostname = resolve_hostname(responding_addr)
                    if hostname != responding_addr:
                        addr_display = f"{hostname} ({responding_addr})"
                    else:
                        addr_display = responding_addr
                
                print(f"{ttl:2d}  {addr_display}", end='')
                
                for addr, rtt in hop_results:
                    if rtt is not None:
                        print(f"  {rtt:.3f} ms", end='')
                    else:
                        print("  *", end='')
                print()
            else:
                print(f"{ttl:2d}  ", end='')
                for _ in range(nqueries):
                    print("*", end=' ')
                print()
        
        if reached_destination or current_addr == dest_addr:
            break
    
    if show_summary:
        print("\nSummary of unanswered probes:")
        total_unanswered = 0
        for hop, count in summary.items():
            if count > 0:
                print(f"Hop {hop}: {count}/{nqueries} probes unanswered")
                total_unanswered += count
        if total_unanswered == 0:
            print("All probes were answered")
    
    udp_socket.close()
    icmp_socket.close()


def main():
    """Main function to parse arguments and execute traceroute."""
    parser = argparse.ArgumentParser(
        description='Print the route packets take to network host',
        formatter_class=argparse.RawDescriptionHelpFormatter)
    
    parser.add_argument('destination', help='Destination host (IP or hostname)')
    parser.add_argument('-m', '--max-hops', type=int, metavar='max_hops',
                        default=30,
                        help='Maximum number of hops to probe (default: 30)')
    parser.add_argument('-n', '--numeric', action='store_true',
                        help='Print hop addresses numerically')
    parser.add_argument('-q', '--queries', type=int, metavar='nqueries',
                        default=3,
                        help='Number of probes per hop (default: 3)')
    parser.add_argument('-S', '--summary', action='store_true',
                        help='Print summary of unanswered probes')
    
    args = parser.parse_args()
    
    my_traceroute(args.destination, max_hops=args.max_hops, 
               nqueries=args.queries, numeric=args.numeric,
               show_summary=args.summary)


if __name__ == '__main__':
    main()