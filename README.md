# NetArchitect CLI 🌐🏗️
### Automated Network Topology & Configuration Generator

**NetArchitect CLI** is a data-driven, Python-based NetDevOps automation tool designed for network engineers and enterprise architects. It bridges the gap between high-level business requirements and production-ready network deployments.

By defining your network in a simple YAML file, NetArchitect automatically calculates flawless VLSM IP schemas, generates professional visual topology diagrams, and outputs production-ready Cisco IOS configurations with automated OSPF routing.

---

## 🌟 Key Features

*   **Global VLSM IPAM Engine:** Automatically calculates optimal subnet sizes from a global IP pool, preventing overlaps across multi-site deployments.
*   **Automated OSPF Routing:** Generates enterprise-grade OSPF configurations, including dynamic `/30` WAN IP allocation, Loopback Router-IDs, and `passive-interface` security best practices.
*   **Visual Topology Generation:** Renders clean, professional network diagrams (PNG) using Graphviz, supporting both hierarchical and redundant topologies.
*   **Jinja2 Templating:** Outputs valid Cisco IOS configurations (VLANs, SVIs, DHCP, Interfaces) ready to be copied and pasted into production routers.
*   **Configuration-as-Code:** 100% data-driven. Scale from 2 sites to 20 sites by simply editing a YAML file—zero Python code changes required.

---

## 🏛️ Architecture & Design Philosophy

NetArchitect is built to reflect real-world enterprise design choices:
*   **Topology Flexibility:** Supports both **Linear (Transparent/Bridged Firewall)** topologies for strict security, and **Fork (Routed Firewall)** topologies for high-throughput, low-latency internal LANs (ideal for VR/Video studios).
*   **Security First:** Automatically enforces OSPF security by setting `passive-interface default` and explicitly enabling routing only on designated WAN links.
*   **Future Roadmap:** Currently optimized for Enterprise Core/Distribution (OSPF). Future releases will include Edge Automation (eBGP for multi-homed ISPs) and Security Edge (NAT/PAT and Zone-Based Firewalls).

---

## 🛠️ Prerequisites

Before running the tool, ensure you have the following installed on your system:

1.  **Python 3.8 or higher**
2.  **Graphviz System Package** (Required for rendering topology images):
    *   **Ubuntu/Debian/Kali:** `sudo apt install graphviz`
    *   **macOS:** `brew install graphviz`
    *   **Windows:** Download and install from [graphviz.org](https://graphviz.org/download/) (ensure it is added to your PATH).

---

## 🚀 Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/Gkimkin/netarchitecture-generator.git 
    cd netarchitecture-generator
    ```

2.  **Install Python dependencies:**
    ```bash
    pip3 install -r requirements.txt
    ```

---

## 🧪 Usage & Testing Examples

NetArchitect comes with three pre-built examples in the `examples/` directory to help you test its capabilities immediately.

### 1. The "Hello World" (Basic 2-Site WAN)
Perfect for understanding the basic flow of the tool.
```bash
python3 src/topology_generator.py generate -c examples/two_site_basic.yaml -o output/basic
```
---

**2. Multi-Site Scaling (3-Site Star Topology)**
Demonstrates how the tool scales to multiple branches without changing any Python code.
```bash
python3 src/topology_generator.py generate -c examples/three_site_star.yaml -o output/star
```

---

<b>3. Enterprise Showcase (Multi-ISP Redundant Design)</b> ⭐
This is the ultimate test. It generates a dual-homed HQ (Safaricom + Airtel), a cost-effective single-ISP branch, and a private MPLS backup link. It features redundant firewalls and dashed/solid lines to indicate primary vs. backup paths.
```bash
python3 src/topology_generator.py generate -c examples/multi_isp_redundant.yaml -o output/enterprise
```

---

**Generating Your Own Design**
You can scaffold a new, editable configuration file at any time:
```bash
# Create a new config file
python3 src/topology_generator.py init -o my_network.yaml

# Edit the YAML file with your favorite text editor
nano my_network.yaml

# Generate your custom topology and configs
python3 src/topology_generator.py generate -c my_network.yaml -o output/custom
```

---

<p>🤝 <b>Contributing</b></p> 
Contributions are welcome! Please read CONTRIBUTING.md for guidelines on how to add new features (like BGP templates or NAT rules) without breaking the core logic.

---

🛡️ <b>Security & Ethical Use</b>
   <p><b>Safe Parsing:</b>Uses yaml.safe_load() to prevent deserialization vulnerabilities.</p> 
    <p><b>Local Execution:</b> Runs entirely offline on your local machine. No data is sent to external servers.</p> 
    <p><b>Disclaimer:</b> This tool is designed for authorized network planning, educational purposes, and legitimate enterprise automation. Always review generated configurations before deploying to production networks.</p> 

---
📄 **License**

This project is licensed under the MIT License - see the LICENSE
 file for details.

