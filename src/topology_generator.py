import os
import argparse
import yaml
from diagrams import Diagram, Cluster
from diagrams.generic.network import Router, Switch, Firewall
from diagrams.onprem.network import Internet
from diagrams.onprem.client import Users
from ipam_engine import generate_ipam_csv, generate_cisco_configs

# Map YAML node "type" strings to diagrams classes
NODE_TYPES = {
    "router": Router,
    "switch": Switch,
    "firewall": Firewall,
    "cloud": Internet,   # WAN / ISP cloud icon
    "user": Users,
}

def load_config(config_path):
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)
    if not config or "sites" not in config:
        raise ValueError("Invalid config: missing 'sites'.")
    return config

def _normalize_links(network_data):
    """Merge explicit `links` (dicts) and legacy `wan_links` (tuples) into one list."""
    links = list(network_data.get("links", []))
    for wl in network_data.get("wan_links", []):
        if isinstance(wl, (list, tuple)):
            d = {"from": wl[0], "to": wl[1]}
            if len(wl) >= 3:
                d["label"] = wl[2]
            links.append(d)
    return links

def generate_topology(network_data, output_dir="output"):
    os.makedirs(output_dir, exist_ok=True)
    graph_attr = {"fontsize": "14", "bgcolor": "white", "pad": "0.5", "compound": "true"}
    project_name = network_data.get("project_name", "Network_Topology")
    direction = network_data.get("direction", "TB")
    auto_connect = network_data.get("auto_connect", True)
    output_path = os.path.join(output_dir, "topology")

    with Diagram(project_name, graph_attr=graph_attr, show=False,
                 filename=output_path, direction=direction):
        nodes = {}

        # 1. External clouds (ISPs / WAN) — drawn OUTSIDE site clusters
        for c in network_data.get("external", {}).get("clouds", []):
            nodes[c["name"]] = Internet(c.get("label", c["name"]))

        # 2. Sites (clusters) and their devices
        for site_name, site_data in network_data.get("sites", {}).items():
            with Cluster(f"Site: {site_name}"):
                for r in site_data.get("routers", []):
                    nodes[r] = Router(r)
                for f in site_data.get("firewalls", []):
                    nodes[f] = Firewall(f)
                for s in site_data.get("switches", []):
                    nodes[s] = Switch(s)
                for u in site_data.get("users", []):
                    nodes[u] = Users(u)

                # Optional auto-hierarchy for simple configs
                if auto_connect:
                    routers = site_data.get("routers", [])
                    fws = site_data.get("firewalls", [])
                    sws = site_data.get("switches", [])
                    us = site_data.get("users", [])
                    if routers and fws:
                        for f in fws:
                            nodes[routers[0]] >> nodes[f]
                    if routers and sws:
                        for s in sws:
                            nodes[routers[0]] >> nodes[s]
                    if sws and us:
                        for u in us:
                            nodes[sws[0]] >> nodes[u]

        # 3. Explicit links (with labels + dashed styling for redundancy)
        for L in _normalize_links(network_data):
            a, b = L.get("from"), L.get("to")
            if a in nodes and b in nodes:
                edge = nodes[a] >> nodes[b]
                if L.get("label"): edge.label = L["label"]
                if L.get("style"): edge.style = L["style"]   # e.g. "dashed"
                if L.get("color"): edge.color = L["color"]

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

def cmd_init(output_path, force=False):
    if os.path.exists(output_path) and not force:
        print(f"[!] '{output_path}' already exists. Use -f to overwrite, or -o to specify a new name.")
        return
        
    with open(output_path, "w") as f:
        f.write(SAMPLE_CONFIG)
    print(f"[+] Sample config written to '{output_path}'.")
    print(f"[+] Now run:  python3 src/topology_generator.py generate -c {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate network topology diagrams from a YAML config.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create a sample config.yaml")
    p_init.add_argument("-o", "--output", type=str, default="config.yaml",
                        help="Path to write the sample config (default: config.yaml)")
    p_init.add_argument("-f", "--force", action="store_true", 
                        help="Overwrite the file if it already exists")

    p_gen = sub.add_parser("generate", help="Render a topology diagram")
    p_gen.add_argument("-c", "--config", type=str, default="config.yaml")
    p_gen.add_argument("-o", "--output", type=str, default="output")

    args = parser.parse_args()
    if args.command == "init":
        cmd_init(args.output, force=args.force)
    elif args.command == "generate":
        try:
            cfg = load_config(args.config)
            generate_topology(cfg, output_dir=args.output)
            generate_ipam_csv(cfg, output_dir=args.output)
            generate_cisco_configs(cfg, output_dir=args.output) # <-- ADD THIS
        except Exception as e:
            print(f"[!] Error: {e}")
