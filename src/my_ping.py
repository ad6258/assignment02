
import argparse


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