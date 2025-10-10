## Documentation:
docs/_build/html/index.html

## Requirement:
Python 3.6 or higher. No external dependencies.


## How to run:
sudo python3 my_ping.py <destination> [filters]
python pktsniffer.py -r <pcap_file> [filters] [-c count]


## my_ping.py Filters:
| Filter          | Syntax        | Description                                                |
|-----------------|---------------|------------------------------------------------------------|
| **Count**       | `-c <number>` | Send/recevive count ECHO_RESPONSE packets                  |
| **Wait**        | `-i <wait>`   | Wait for wait seconds between sending pkts                 |
| **Packet Size** | `-s <size>`   | Specify the number of data bytes to be sent Default is 56  |
| **Timeout**     | `-t <time>`   | Specify a timeout in seconds before ping exits             |

## my_traceroute.py Filters:
| Filter          | Syntax          | Description                                                         |
|-----------------|-----------------|---------------------------------------------------------------------|
| **Print order** | `-n`            | Print hop addresses numerically                                     |
| **Query No**    | `-q <nqueries>` | Set the number of probes per TTL to nqueries                        |
| **Summary**     | `-S`            | Print a summary of # of probes that were not answered for each hop  |

## Usage Examples

### Basic Usage

**Show help information:**
```bash
sudo python3 my_ping.py -h
sudo python3 my_traceroute.py -h
```

### my_ping.py
**Basic ping (unlimited, press Ctrl+C to stop)**
```bash
sudo python3 my_ping.py google.com
```

**Send 5 ping packets**
```bash
sudo python3 my_ping.py -c 5 google.com
```

**Ping with 2-second interval between packets**
```bash
sudo python3 my_ping.py -c 10 -i 2 8.8.8.8
```

**Custom packet size (100 bytes of data)**
```bash
sudo python3 my_ping.py -c 5 -s 100 google.com
```

**Ping with 10-second timeout**
```bash
sudo python3 my_ping.py -t 10 1.1.1.1
```

**Fast ping with 0.5 second interval**
```bash
sudo python3 my_ping.py -c 20 -i 0.5 google.com
```

**All options combined**
```bash
sudo python3 my_ping.py -c 20 -i 0.5 -s 64 -t 30 google.com
```

### my_traceroute.py
**Basic traceroute**
```bash
sudo python3 my_traceroute.py google.com
```

**Traceroute with numeric output (no DNS resolution, faster)**
```bash
sudo python3 my_traceroute.py -n 8.8.8.8
```

**5 queries per hop instead of default 3**
```bash
sudo python3 my_traceroute.py -q 5 google.com
```

**Show summary of unanswered probes**
```bash
sudo python3 my_traceroute.py -S google.com
```

**Limit to 15 hops maximum**
```bash
sudo python3 my_traceroute.py -m 15 1.1.1.1
```

**Traceroute to localhost (quick test)**
```bash
sudo python3 my_traceroute.py 127.0.0.1
```

**All options combined**
```bash
sudo python3 my_traceroute.py google.com -q 5 -n -S
```