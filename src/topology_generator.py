import os
import argparse
import yaml
from diagrams import Diagram, Cluster
from diagrams.generic.network import Router, Switch
from diagrams.onprem.client import Users

def load_config(config_path):
    """Loads and validates the YAML configuration file."""
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")
    
    with open(config_path, 'r') as file:
        config = yaml.safe_load(file)
    
    # Basic validation to ensure required keys exist
    if 'project_name' not in config or 'sites' not in config:
        raise ValueError("Invalid config: Missing 'project_name' or 'sites'.")
        
    return config

def generate_topology(network_data, output_dir="output"):
    """
    Parses a network dictionary and generates a visual topology map 
    using the 'diagrams' library.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    graph_attr = {"fontsize": "14", "bgcolor": "white", "pad": "0.5"}
    project_name = network_data.get("project_name", "Network_Topology")
    output_path = os.path.join(output_dir, "topology")

    with Diagram(project_name, graph_attr=graph_attr, show=False, 
                 filename=output_path, direction="TB"):
        
        nodes = {}
        
        # 1. Create Sites (Clusters) and Devices (Nodes)
        for site_name, site_data in network_data.get("sites", {}).items():
            with Cluster(f"Site: {site_name}"):
                
                for r_name in site_data.get("routers", []):
                    nodes[r_name] = Router(r_name)
                for s_name in site_data.get("switches", []):
                    nodes[s_name] = Switch(s_name)
                for u_name in site_data.get("users", []):
                    nodes[u_name] = Users(u_name)

                # Auto-connect switches to the first router in the site
                site_routers = site_data.get("routers", [])
                site_switches = site_data.get("switches", [])
                site_users = site_data.get("users", [])

                if site_routers and site_switches:
                    core_router = nodes[site_routers[0]]
                    for s_name in site_switches:
                        core_router >> nodes[s_name]
                
                if site_switches and site_users:
                    access_switch = nodes[site_switches[0]]
                    for u_name in site_users:
                        access_switch >> nodes[u_name]

        # 2. Create WAN / Inter-site Links
        for link in network_data.get("wan_links", []):
            node_a_name, node_b_name = link
            if node_a_name in nodes and node_b_name in nodes:
                nodes[node_a_name] >> nodes[node_b_name]

    print(f"[+] Success! Topology generated at: {output_path}.png")

SAMPLE_CONFIG = """\
# VRQ Multi-Site Example — edit this file and run:
#   python3 src/topology_generator.py generate -c config.yaml
project_name: "MyNetwork_Demo"

sites:
  Site_A:
    routers: [Core_Router_A]
    switches: [Access_SW_A1, Access_SW_A2]
    users: [Users_A]
  Site_B:
    routers: [Core_Router_B]
    switches: [Access_SW_B1]
    users: [Users_B]
  Site_C:
    routers: [Core_Router_C]
    switches: [Access_SW_C1]
    users: [Users_C]

wan_links:
  - [Core_Router_A, Core_Router_B]
  - [Core_Router_A, Core_Router_C]
"""

def cmd_init(output_path):
    """Writes a sample config.yaml so users can generate a demo instantly."""
    if os.path.exists(output_path):
        print(f"[!] '{output_path}' already exists. Not overwriting.")
        return
    with open(output_path, "w") as f:
        f.write(SAMPLE_CONFIG)
    print(f"[+] Sample config written to '{output_path}'.")
    print(f"[+] Now run:  python3 src/topology_generator.py generate -c {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate network topology diagrams from a YAML config."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 'init' subcommand
    init_parser = subparsers.add_parser("init", help="Create a sample config.yaml")
    init_parser.add_argument("-o", "--output", type=str, default="config.yaml",
                             help="Path to write the sample config (default: config.yaml)")

    # 'generate' subcommand
    gen_parser = subparsers.add_parser("generate", help="Render a topology diagram")
    gen_parser.add_argument("-c", "--config", type=str, default="config.yaml",
                            help="Path to the YAML configuration file")
    gen_parser.add_argument("-o", "--output", type=str, default="output",
                            help="Output directory for generated files")

    args = parser.parse_args()

    if args.command == "init":
        cmd_init(args.output)
    elif args.command == "generate":
        try:
            network_config = load_config(args.config)
            generate_topology(network_config, output_dir=args.output)
        except Exception as e:
            print(f"[!] Error: {e}")
