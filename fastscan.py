import asyncio
import socket
import argparse
import sys
from datetime import datetime

def print_banner():
    """
    Displays the custom ASCII banner and credits.
    """
    banner = """
      ___         _    ___               
     | __|_ _ ___| |_ / __|__ __ _ _ _   
     | _/ _` (_-<|  _\__ \/ _/ _` | ' \  
     |_|\__,_/__/ \__|___/\__\__,_|_||_| 
                                         
    =========================================
          High-Speed CLI Port Scanner
                 Made by Pankaj
    =========================================
    """
    print(banner)

async def scan_port(ip, port, timeout):
    """
    Attempts to establish a TCP connection to a specific port.
    Returns the port number and a boolean indicating if it is open.
    """
    try:
        conn = asyncio.open_connection(ip, port)
        reader, writer = await asyncio.wait_for(conn, timeout=timeout)
        
        writer.close()
        await writer.wait_closed()
        return port, True
    except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
        return port, False

async def main_scanner(target, ports, concurrency, timeout):
    """
    Manages the pool of concurrent scanning tasks using a semaphore.
    """
    print_banner()
    
    try:
        target_ip = socket.gethostbyname(target)
    except socket.gaierror:
        print(f"[-] Error: Could not resolve hostname '{target}'")
        sys.exit(1)

    print("-" * 41)
    print(f"Target      : {target} ({target_ip})")
    print(f"Time Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Concurrency : {concurrency} workers | Timeout: {timeout}s")
    print("-" * 41)

    open_ports = []
    semaphore = asyncio.Semaphore(concurrency)

    async def worker(port):
        async with semaphore:
            p, is_open = await scan_port(target_ip, port, timeout)
            if is_open:
                print(f"[+] Port {p:<5} is OPEN")
                open_ports.append(p)

    tasks = [worker(port) for port in ports]
    await asyncio.gather(*tasks)

    print("-" * 41)
    print(f"Scan complete. Found {len(open_ports)} open port(s).")
    print("-" * 41)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="High-Speed Asynchronous Port Scanner by Pankaj")
    parser.add_argument("target", help="Target IP address or domain name (e.g., example.com)")
    parser.add_argument("-p", "--ports", default="1-1024", help="Port range (e.g., 1-1024) or comma-separated list (e.g., 80,443)")
    parser.add_argument("-c", "--concurrency", type=int, default=1000, help="Number of concurrent connection tasks (default: 1000)")
    parser.add_argument("-t", "--timeout", type=float, default=1.0, help="Connection timeout in seconds (default: 1.0)")

    args = parser.parse_args()

    ports_to_scan = []
    if "-" in args.ports:
        try:
            start, end = map(int, args.ports.split("-"))
            ports_to_scan = list(range(start, end + 1))
        except ValueError:
            print("[-] Error: Invalid port range format. Use Start-End (e.g., 1-1024)")
            sys.exit(1)
    else:
        try:
            ports_to_scan = [int(p.strip()) for p in args.ports.split(",")]
        except ValueError:
            print("[-] Error: Invalid port format. Use comma-separated integers (e.g., 80,443)")
            sys.exit(1)

    try:
        asyncio.run(main_scanner(args.target, ports_to_scan, args.concurrency, args.timeout))
    except KeyboardInterrupt:
        print("\n[-] Scan cancelled by user.")
        sys.exit(0)