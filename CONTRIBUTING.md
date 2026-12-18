# Contributing to NetArchitect CLI

Thank you for your interest in contributing! 

## How to add a new feature (e.g., BGP or NAT)
1. Do not modify the core Python logic unless necessary.
2. Create a new Jinja2 template in the `templates/` directory (e.g., `bgp.j2`).
3. Update `ipam_engine.py` to pass the necessary data to your new template.
4. Submit a Pull Request with a description of your new feature.

## Reporting Bugs
If you find a VLSM calculation error or a Graphviz rendering bug, please open an Issue with your `config.yaml` attached so we can reproduce it.
