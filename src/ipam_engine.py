import jinja2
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


def mask_to_wildcard(mask_str):
    """Converts a subnet mask (e.g., 255.255.255.0) to a wildcard mask (0.0.0.255)."""
    return '.'.join(str(255 - int(x)) for x in mask_str.split('.'))

def generate_cisco_configs(network_data, output_dir="output"):
    """Generates Cisco router configs with OSPF, Loopbacks, and WAN IPs."""
    os.makedirs(output_dir, exist_ok=True)
    
    template_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'templates')
    if not os.path.exists(template_dir): template_dir = 'templates'
        
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(template_dir), trim_blocks=True, lstrip_blocks=True)
    template = env.get_template('cisco_router.j2')
    
    ip_pool = network_data.get("ip_pool")
    wan_pool_cidr = network_data.get("wan_pool")
    ospf_area = network_data.get("ospf_area", 0)
    
    if not ip_pool: return

    # 1. Initialize Pools
    available_lan_subnets = [ipaddress.ip_network(ip_pool)]
    wan_subnets = list(ipaddress.ip_network(wan_pool_cidr).subnets(new_prefix=30)) if wan_pool_cidr else []
    wan_idx = 0

    # 2. Process Sites (LAN IPAM)
    site_allocations_map = {}
    for site_name, site_data in network_data.get("sites", {}).items():
        ip_reqs = site_data.get("ip_requirements", {})
        vlans = ip_reqs.get("vlans", [])
        
        allocs, available_lan_subnets = allocate_vlans(available_lan_subnets, vlans)
        site_allocations_map[site_name] = allocs

    # 3. Process WAN Links (Allocate /30 subnets)
    # FIX: Create a mapping of Router Hostname -> Site Name
    router_to_site = {}
    for site_name, site_data in network_data.get("sites", {}).items():
        for r in site_data.get("routers", []):
            router_to_site[r] = site_name

    router_wan_interfaces = {site: [] for site in network_data['sites'].keys()}

    for link in network_data.get("links", []):
        src, dst = link.get("from"), link.get("to")
        
        # Check if both ends are routers we know about
        if src in router_to_site and dst in router_to_site:
            src_site = router_to_site[src]
            dst_site = router_to_site[dst]
            
            if wan_idx < len(wan_subnets):
                subnet = wan_subnets[wan_idx]
                src_ip = str(subnet.network_address + 1)
                dst_ip = str(subnet.network_address + 2)
                mask = str(subnet.netmask)
                wildcard = mask_to_wildcard(mask)
                
                src_iface = f"GigabitEthernet0/{len(router_wan_interfaces[src_site])}"
                dst_iface = f"GigabitEthernet0/{len(router_wan_interfaces[dst_site])}"
                
                router_wan_interfaces[src_site].append({
                    'interface': src_iface, 'ip': src_ip, 'mask': mask, 
                    'wildcard': wildcard, 'remote_router': dst
                })
                router_wan_interfaces[dst_site].append({
                    'interface': dst_iface, 'ip': dst_ip, 'mask': mask, 
                    'wildcard': wildcard, 'remote_router': src
                })
                wan_idx += 1

    # 4. Render Configs per Router
    for site_name, site_data in network_data.get("sites", {}).items():
        routers = site_data.get("routers", ["Router"])
        hostname = routers[0]
        
        loopback_ip = f"192.168.{list(network_data['sites'].keys()).index(site_name) + 1}.1"
        
        lan_interfaces = []
        ospf_nets = []
        for alloc in site_allocations_map.get(site_name, []):
            original_vlan = next((v for v in site_data['ip_requirements']['vlans'] if v['name'] == alloc['vlan_name']), {})
            wildcard = mask_to_wildcard(alloc['mask'])
            
            lan_interfaces.append({
                'id': original_vlan.get('id', 99),
                'name': alloc['vlan_name'],
                'description': original_vlan.get('description', 'No_Description'),
                'ip': alloc['gateway'],
                'mask': alloc['mask'],
                'network': alloc['network']
            })
            ospf_nets.append({'ip': alloc['network'], 'wildcard': wildcard})
            
        for wan in router_wan_interfaces.get(site_name, []):
            net_addr = str(ipaddress.ip_interface(f"{wan['ip']}/{wan['mask']}").network.network_address)
            ospf_nets.append({'ip': net_addr, 'wildcard': wan['wildcard']})
            
        ospf_nets.append({'ip': loopback_ip, 'wildcard': '0.0.0.0'})

        config_text = template.render(
            hostname=hostname,
            loopback_ip=loopback_ip,
            ospf_area=ospf_area,
            lan_interfaces=lan_interfaces,
            wan_interfaces=router_wan_interfaces.get(site_name, []),
            ospf_networks=ospf_nets
        )
        
        config_path = os.path.join(output_dir, f"{hostname}.txt")
        with open(config_path, "w") as f:
            f.write(config_text)
        print(f"[+] Success! Cisco config with OSPF generated at: {config_path}")
