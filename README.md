# 🔍 NmapEngine — Python-Powered Nmap Automation Engine

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Nmap-Required-green?style=for-the-badge&logo=linux&logoColor=white" />
  <img src="https://img.shields.io/badge/Platform-Linux%20%7C%20Windows%20%7C%20macOS-lightgrey?style=for-the-badge" />
  <img src="https://img.shields.io/badge/UI-TrueColor-purple?style=for-the-badge" />
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" />
</p>

> **Stop memorizing Nmap flags. Pick a target, pick a scan, export the report.**

NmapEngine is a Python-powered Nmap automation engine that replaces repetitive command-line usage with predefined scan profiles and a clean, menu-driven interface. Lock in a target once, run as many scans as you like against it, and export polished HTML or Markdown reports with a single keypress.

---

## ✨ Features

- 🎯 **Predefined Scan Profiles** — Common Nmap scans pre-configured and ready to use
- 🌐 **Multi-Target Input** — Single IPs (IPv4/IPv6), CIDR subnets, octet ranges, domains, comma/space-separated lists, and `.txt` host files
- 🛡️ **Input Validation** — Every target is validated, and flag-injection attempts (e.g. `-oN`, `--script`) are blocked
- 📌 **Persistent Active Target** — Set your target once and reuse it across scan modules, with a live status bar and a menu option to switch anytime
- 🧩 **Structured Result Parsing** — Host status, MAC/vendor, OS guesses, open/filtered ports, service versions, and NSE script results, parsed from Nmap's XML output
- 📜 **Full Raw Output Included** — The complete raw Nmap output follows the structured view, so no detail is lost
- 📄 **HTML & Markdown Reports** — Dark-mode HTML and clean Markdown exports saved to `reports/` with one keypress
- 🎨 **Zero-Dependency TrueColor UI** — Native 24-bit ANSI colors on Windows and Linux with automatic TTY detection (no `colorama`)
- 🔁 **Streamlined Workflow** — Banner shows only on launch, and an action bar after each scan offers export, re-run, or return to menu
- 💪 **Resilient by Design** — Handles `Ctrl+C`, timeouts, missing Nmap binaries, and privilege errors without crashing

---

## 📋 Available Scan Profiles

| # | Scan Profile            | Description                                                                                            |
| - | ----------------------- | ------------------------------------------------------------------------------------------------------ |
| 1 | **Ping Scan**           | Discover live hosts without performing a port scan (`-sn`)                                             |
| 2 | **Fast Scan**           | Quickly scan the most common ports on the target (`-F`)                                                |
| 3 | **SYN Stealth Scan**    | Perform a stealthy TCP SYN scan to identify open ports (`-sS`)                                         |
| 4 | **Service Detection**   | Identify running services and their versions (`-sV`)                                                   |
| 5 | **OS Detection**        | Attempt to determine the target operating system (`-O`)                                                |
| 6 | **UDP Scan**            | Scan UDP ports and discover UDP-based services (`-sU`)                                                 |
| 7 | **Aggressive Scan**     | Comprehensive scan including OS detection, version detection, NSE scripts, and traceroute (`-A`)       |
| 8 | **Vulnerability Scan**  | Execute Nmap NSE vulnerability scripts against the target (`--script vuln`)                            |
| 9 | **Web Technology Scan** | Enumerate web technologies, HTTP headers, page titles, and common web resources using NSE HTTP scripts |

> Scan options may vary based on your version. Run the tool to see the full live menu.

---

## 🚀 Demo

```
 NmapEngine — Network Intelligence Suite

 Active Target: scanme.nmap.org                      [ T ] Change Target
------------------------------------------------------------

[1] Ping Scan               |  [2] Fast Scan
[3] SYN Stealth Scan        |  [4] Service Detection
[5] OS Detection            |  [6] UDP Scan
[7] Aggressive Scan         |  [8] Vulnerability Scan
[9] Web Tech Scan           |

[T] Change Target           |  [0] Exit

------------------------------------------------------------

nmap-engine > Select a module: 4

[*] Starting Service Detection Scan...
[*] Command: nmap -sV scanme.nmap.org

HOST   scanme.nmap.org  (up)

PORT      STATE SERVICE VERSION
22/tcp    open  ssh     OpenSSH
80/tcp    open  http    Apache httpd

[✓] Scan completed successfully.

[H] Export HTML   [M] Export Markdown   [R] Re-run   [Enter] Main Menu
```

---

## 🎯 Target Input

NmapEngine accepts a wide range of target formats. All input is validated before it ever reaches Nmap.

| Format                  | Example                                  |
| ----------------------- | ---------------------------------------- |
| Single IPv4             | `192.168.1.1`                            |
| Single IPv6             | `2001:db8::1`                            |
| Octet range             | `192.168.1.1-50`                         |
| Subnet (CIDR)           | `192.168.1.0/24`                         |
| Domain / hostname       | `example.com`                            |
| Comma-separated list    | `192.168.1.1, 192.168.1.5, example.com`  |
| Space-separated list    | `192.168.1.1 192.168.1.5 example.com`    |
| `.txt` host file        | `targets.txt`                            |

### `.txt` Host Files

Provide a path to a text file with one host per line. Empty lines and `#` comments are ignored:

```
# Web servers
192.168.1.10
192.168.1.11

# Internal subnet
10.0.0.0/24
```

### Input Safety

Targets that look like Nmap flags or contain injection attempts (for example `-oN out.txt` or `--script ...`) are rejected, so a typed target can never alter the scan command.

---

## 📌 Persistent Active Target

Once you set a target, it stays active across every scan module. A live status bar shows the current target at all times, so you can run Ping → Service Detection → Vulnerability Scan against the same host without retyping anything. Use the **Change Target** menu option whenever you want to switch.

---

## 📊 Results & Reports

### Structured Output

NmapEngine runs Nmap with XML output under the hood and parses it into a readable summary covering:

- Host status (up/down)
- MAC address and vendor
- OS guesses
- Open and filtered ports
- Service names and versions
- NSE script results

The complete raw Nmap output is printed after the structured view, so nothing is ever hidden.

### Exports

After each scan, an action bar lets you save the results:

| Key   | Action                                            |
| ----- | ------------------------------------------------- |
| `H`   | Export a dark-mode, NmapEngine-branded **HTML** report |
| `M`   | Export a clean **Markdown** report                |
| `R`   | Re-run the same scan                              |
| Enter | Return to the main menu                           |

Reports are saved to the `reports/` directory in the project root.

---

## 🛠️ Requirements

- Python **3.8+**
- [Nmap](https://nmap.org/download.html) installed and available in system `PATH`
- `python-nmap` library
- A terminal with 24-bit TrueColor support (Windows Terminal, most modern Linux/macOS terminals). Colors are disabled automatically when output isn't a TTY.

---

## 📦 Installation

**1. Clone the repository**
```bash
git clone https://github.com/abdul-haseeb0/NmapEngine.git
cd NmapEngine
```

**2. Install Python dependencies**
```bash
pip install -r requirements.txt
```

**3. Ensure Nmap is installed**

- **Linux (Debian/Ubuntu):**
  ```bash
  sudo apt install nmap
  ```
- **macOS:**
  ```bash
  brew install nmap
  ```
- **Windows:** Download from [nmap.org](https://nmap.org/download.html) and add to PATH

---

## ▶️ Usage

```bash
python main.py
```

> **Note:** Some scan types (e.g., OS Detection, SYN Scan) require **root/administrator privileges**. If they're missing, NmapEngine tells you instead of crashing.

```bash
# Linux / macOS
sudo python main.py

# Windows (run terminal as Administrator)
python main.py
```

### Typical Workflow

1. Launch the tool and set your **target**
2. Pick a **scan module** from the menu
3. Review the structured results and raw output
4. Press `H` or `M` to **export**, `R` to **re-run**, or Enter to go back
5. Run more scans on the same target, or switch targets from the menu

---

## 📁 Project Structure

```
NmapEngine/
│
├── main.py                    # Application entry point & CLI workflow
├── LICENSE
├── README.md
│
├── core/
│   ├── __init__.py
│   └── base_scanner.py        # Base scanner class, XML capture & result parsing
│
├── scans/
│   ├── __init__.py
│   ├── aggressive_scan.py     # Aggressive scan (-A)
│   ├── fast_scan.py           # Fast scan (-F)
│   ├── os_detection.py        # OS detection (-O)
│   ├── ping_scan.py           # Host discovery
│   ├── service_detection.py   # Service/version detection (-sV)
│   ├── syn_stealth_scan.py    # SYN stealth scan (-sS)
│   ├── udp_scan.py            # UDP scan (-sU)
│   ├── vuln_scanner.py        # NSE vulnerability scans
│   └── web_tech_scan.py       # Web enumeration & HTTP NSE scripts
│
├── utils/
│   ├── __init__.py
│   ├── ui.py                  # Banner, menus, status bar, output formatting
│   ├── theme.py               # Zero-dependency 24-bit ANSI TrueColor theme
│   ├── validator.py           # Target validation & .txt host file parsing
│   └── exporter.py            # HTML & Markdown report generation
│
└── reports/                   # Exported HTML & Markdown reports
```

---

## ⚙️ How It Works

1. The tool launches and shows the banner and **interactive scan menu**
2. You set an **active target** (IP, range, subnet, domain, list, or `.txt` file)
3. `validator.py` checks the input and blocks anything that looks like flag injection
4. You pick a **scan module**, and NmapEngine builds the `nmap` command and runs it with XML output captured
5. `base_scanner.py` parses the XML into a structured summary, then prints the full raw output
6. The action bar lets you **export** (HTML/Markdown) via `exporter.py`, **re-run**, or return to the menu
7. The active target persists, so you can chain scans or switch targets at any time

---

## 🔒 Legal & Ethical Disclaimer

> ⚠️ **This tool is intended for authorized network testing and educational purposes only.**
> Scanning networks or systems without explicit permission from the owner is **illegal** and unethical.
> The author assumes no responsibility for any misuse of this tool.
> Always ensure you have proper authorization before scanning any network.

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

1. Fork the repository
2. Create your feature branch: `git checkout -b feature/new-scan-profile`
3. Commit your changes: `git commit -m 'Add new scan profile'`
4. Push to the branch: `git push origin feature/new-scan-profile`
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Abdul Haseeb**
- GitHub: [@abdul-haseeb0](https://github.com/abdul-haseeb0)

---

<p align="center">
  Made with ❤️ and Python | Happy Scanning (ethically)!
</p>
