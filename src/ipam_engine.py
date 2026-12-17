import csv
import os
import math
import ipaddress

def calculate_subnet_prefix(required_hosts):
    """Calculates the smallest subnet prefix length that fits the required hosts."""
    n = math.ceil(math.log2(required_hosts + 2))
    return 32 - n

def allocate_vlans(available_subnets, vlans):
    """
    Performs VLSM allocation using a GLOBAL pool of available subnets.
    Returns the allocations AND the updated available_subnets pool.
    """
    sorted_vlans = sorted(vlans, key=lambda x: x['required_ips'], reverse=True)
    allocations = []
    
    for vlan in sorted_vlans:
        needed_prefix = calculate_subnet_prefix(vlan['required_ips'])
        allocated = False
        
        for i, subnet in enumerate(available_subnets):
            if subnet.prefixlen <= needed_prefix:
                carved_subnet = list(subnet.subnets(new_prefix=needed_prefix))[0]
                
                allocations.append({
                    'vlan_name': vlan['name'],
                    'network': str(carved_subnet.network_address),
                    'prefix': str(carved_subnet.prefixlen),
                    'mask': str(carved_subnet.netmask),
                    'gateway': str(carved_subnet.network_address + 1),
                    'usable_start': str(carved_subnet.network_address + 1),
                    'usable_end': str(carved_subnet.broadcast_address - 1),
                    'broadcast': str(carved_subnet.broadcast_address)
                })
                
                # Remove the used block and add the remainder back to the GLOBAL pool
                available_subnets.pop(i)
                remainder = list(subnet.address_exclude(carved_subnet))
                available_subnets.extend(remainder)
                
                # Keep the pool sorted by IP address
                available_subnets.sort(key=lambda x: x.network_address)
                allocated = True
                break
                
        if not allocated:
            raise ValueError(f"IP Pool exhausted! Not enough space for VLAN: {vlan['name']}")
            
    return allocations, available_subnets

def generate_ipam_csv(network_data, output_dir="output"):
    """Reads YAML data, calculates VLSM globally, and writes an IPAM CSV file."""
    os.makedirs(output_dir, exist_ok=True)
    
    ip_pool = network_data.get("ip_pool")
    if not ip_pool:
        print("[!] Warning: 'ip_pool' not found in config. Skipping IPAM generation.")
        return

    csv_path = os.path.join(output_dir, "ipam_report.csv")
    headers = ["Site Name", "VLAN Name", "Network", "Subnet Mask", "Prefix", 
               "Gateway", "Usable Start", "Usable End", "Broadcast"]
               
    # Initialize the GLOBAL pool ONCE
    main_network = ipaddress.ip_network(ip_pool)
    available_subnets = [main_network]
    
    with open(csv_path, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        
        for site_name, site_data in network_data.get("sites", {}).items():
            ip_reqs = site_data.get("ip_requirements", {})
            vlans = ip_reqs.get("vlans", [])
            
            if not vlans:
                continue
                
            # Pass the global pool in, and get the updated pool back
            site_allocations, available_subnets = allocate_vlans(available_subnets, vlans)
            
            for alloc in site_allocations:
                writer.writerow([
                    site_name,
                    alloc['vlan_name'],
                    alloc['network'],
                    alloc['mask'],
                    alloc['prefix'],
                    alloc['gateway'],
                    alloc['usable_start'],
                    alloc['usable_end'],
                    alloc['broadcast']
                ])
                
    print(f"[+] Success! IPAM report generated at: {csv_path}")
