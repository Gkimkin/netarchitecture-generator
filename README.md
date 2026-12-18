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
