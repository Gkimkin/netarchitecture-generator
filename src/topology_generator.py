import os
from diagrams import Diagram, Cluster
# Correct import path for generic network devices
from diagrams.generic.network import Router, Switch
from diagrams.onprem.client import Users

def generate_topology(network_data, output_dir="output"):
    """
    Parses a network dictionary and generates a visual topology map 
    using the 'diagrams' library.
    """
    # Ensure the output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    # Define graph aesthetics
    graph_attr = {
        "fontsize": "14",
        "bgcolor": "white",
        "pad": "0.5"
    }

    project_name = network_data.get("project_name", "Network_Topology")
    output_path = os.path.join(output_dir, "topology")

    # Initialize the Diagram context
    with Diagram(project_name, graph_attr=graph_attr, show=False, 
                 filename=output_path, direction="TB"): # TB = Top to Bottom
        
        nodes = {}  # Dictionary to keep track of created node objects for linking
        
        # 1. Create Sites (Clusters) and Devices (Nodes)
        for site_name, site_data in network_data.get("sites", {}).items():
            with Cluster(f"Site: {site_name}"):
                
                # Create Routers
                for r_name in site_data.get("routers", []):
                    nodes[r_name] = Router(r_name)
                    
                # Create Switches
                for s_name in site_data.get("switches", []):
                    nodes[s_name] = Switch(s_name)
                    
                # Create Users/Endpoints (Optional)
                for u_name in site_data.get("users", []):
                    nodes[u_name] = Users(u_name)

                # Auto-connect switches to the first router in the site
                site_routers = site_data.get("routers", [])
                site_switches = site_data.get("switches", [])
                site_users = site_data.get("users", [])

                if site_routers and site_switches:
                    core_router = nodes[site_routers[0]]
                    for s_name in site_switches:
                        core_router >> nodes[s_name]  # Connect Router to Switch
                
                if site_switches and site_users:
                    access_switch = nodes[site_switches[0]]
                    for u_name in site_users:
                        access_switch >> nodes[u_name] # Connect Switch to Users

        # 2. Create WAN / Inter-site Links
        for link in network_data.get("wan_links", []):
            node_a_name, node_b_name = link
            if node_a_name in nodes and node_b_name in nodes:
                # Draw a line between the two core routers
                nodes[node_a_name] >> nodes[node_b_name]

    print(f"[+] Success! Topology generated at: {output_path}.png")


if __name__ == "__main__":
    # --- SAMPLE DATA ---
    sample_network = {
        "project_name": "VRQ_Startup_MultiSite",
        "sites": {
            "Nairobi_HQ": {
                "routers": ["HQ_Core_Router"],
                "switches": ["HQ_Access_SW1", "HQ_Access_SW2"],
                "users": ["HQ_Employees"]
            },
            "Mombasa_Branch": {
                "routers": ["MBA_Core_Router"],
                "switches": ["MBA_Access_SW1"],
                "users": ["MBA_Employees"]
            }
        },
        "wan_links": [
            ("HQ_Core_Router", "MBA_Core_Router") # Connects the two sites
        ]
    }

    # Run the generator
    generate_topology(sample_network)
