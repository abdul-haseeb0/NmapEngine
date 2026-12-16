import os
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime
from utils.logs_config import get_logger

logger = get_logger()


@dataclass
class PortInfo:
    port: str
    protocol: str
    state: str
    service: str
    version: str
    scripts: list[tuple[str, str]] = field(default_factory=list)


@dataclass
class HostInfo:
    address: str
    hostname: str
    status: str
    mac: str = ""
    vendor: str = ""
    os_matches: list[str] = field(default_factory=list)
    ports: list[PortInfo] = field(default_factory=list)
    host_scripts: list[tuple[str, str]] = field(default_factory=list)


@dataclass
class ScanResult:
    scanner_name: str
    description: str
    target_label: str
    targets: list[str]
    command: str
    timestamp: str
    duration: float
    success: bool
    hosts: list[HostInfo] = field(default_factory=list)
    raw_output: str = ""
    error_message: str | None = None
    interrupted: bool = False


def _parse_nmap_xml(xml_path: str) -> list[HostInfo]:
    if not os.path.exists(xml_path) or os.path.getsize(xml_path) == 0:
        return []

    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
    except ET.ParseError:
        return []

    parsed_hosts = []

    for host_el in root.findall("host"):
        status_el = host_el.find("status")
        status = status_el.get("state", "unknown") if status_el is not None else "unknown"

        address = "Unknown"
        mac = ""
        vendor = ""
        for addr_el in host_el.findall("address"):
            addr_type = addr_el.get("addrtype", "")
            if addr_type in ("ipv4", "ipv6"):
                address = addr_el.get("addr", address)
            elif addr_type == "mac":
                mac = addr_el.get("addr", "")
                vendor = addr_el.get("vendor", "")

        hostname = ""
        hostname_el = host_el.find("hostnames/hostname")
        if hostname_el is not None:
            hostname = hostname_el.get("name", "")

        os_matches = []
        for osmatch in host_el.findall("os/osmatch")[:3]:
            name = osmatch.get("name", "")
            accuracy = osmatch.get("accuracy", "")
            if name:
                os_matches.append(f"{name} ({accuracy}%)" if accuracy else name)

        ports = []
        for port_el in host_el.findall("ports/port"):
            port_id = port_el.get("portid", "")
            protocol = port_el.get("protocol", "")

            state_el = port_el.find("state")
            state = state_el.get("state", "unknown") if state_el is not None else "unknown"

            service_el = port_el.find("service")
            service_name = ""
            version_parts = []
            if service_el is not None:
                service_name = service_el.get("name", "")
                for attr in ("product", "version", "extrainfo"):
                    val = service_el.get(attr)
                    if val:
                        version_parts.append(val)

            port_scripts = []
            for script_el in port_el.findall("script"):
                sid = script_el.get("id", "script")
                sout = script_el.get("output", "").strip()
                if sout:
                    port_scripts.append((sid, sout))

            ports.append(
                PortInfo(
                    port=port_id,
                    protocol=protocol,
                    state=state,
                    service=service_name or "unknown",
                    version=" ".join(version_parts),
                    scripts=port_scripts,
                )
            )

        host_scripts = []
        for script_el in host_el.findall("hostscript/script"):
            sid = script_el.get("id", "script")
            sout = script_el.get("output", "").strip()
            if sout:
                host_scripts.append((sid, sout))

        parsed_hosts.append(
            HostInfo(
                address=address,
                hostname=hostname,
                status=status,
                mac=mac,
                vendor=vendor,
                os_matches=os_matches,
                ports=ports,
                host_scripts=host_scripts,
            )
        )

    return parsed_hosts


class BaseScanner:
    name = "Base Scanner"
    description = "Base Class"
    flags = []
    scripts = []
    timeout = 900  # 15-minute safety ceiling for heavy scans

    def run(self, targets: list[str] | str, target_label: str = "") -> ScanResult:
        if isinstance(targets, str):
            targets = [targets]

        label = target_label or ", ".join(targets)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        base_cmd = ["nmap"] + list(self.flags)
        if self.scripts:
            base_cmd.append(f"--script={','.join(self.scripts)}")

        display_command = " ".join(base_cmd + targets)

        temp_xml = tempfile.NamedTemporaryFile(delete=False, suffix=".xml")
        xml_path = temp_xml.name
        temp_xml.close()

        exec_command = base_cmd + ["-oX", xml_path] + targets
        start_time = time.perf_counter()

        try:
            proc = subprocess.run(
                exec_command,
                check=True,
                text=True,
                capture_output=True,
                timeout=self.timeout,
            )
            duration = round(time.perf_counter() - start_time, 2)
            hosts = _parse_nmap_xml(xml_path)

            raw_sections = [proc.stdout.strip()]
            if proc.stderr and proc.stderr.strip():
                raw_sections.append(f"[Nmap Notices]\n{proc.stderr.strip()}")
            raw_output = "\n\n".join(s for s in raw_sections if s)

            return ScanResult(
                scanner_name=self.name,
                description=self.description,
                target_label=label,
                targets=targets,
                command=display_command,
                timestamp=timestamp,
                duration=duration,
                success=True,
                hosts=hosts,
                raw_output=raw_output,
            )

        except KeyboardInterrupt:
            duration = round(time.perf_counter() - start_time, 2)
            logger.warning(f"Scan interrupted by user: {self.name} on {label}")
            return ScanResult(
                scanner_name=self.name,
                description=self.description,
                target_label=label,
                targets=targets,
                command=display_command,
                timestamp=timestamp,
                duration=duration,
                success=False,
                error_message="Scan canceled by user (Ctrl+C).",
                interrupted=True,
            )

        except subprocess.TimeoutExpired as exc:
            duration = round(time.perf_counter() - start_time, 2)
            logger.error(f"Scan timed out after {self.timeout}s: {self.name}")
            partial = exc.stdout.decode(errors="ignore") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            return ScanResult(
                scanner_name=self.name,
                description=self.description,
                target_label=label,
                targets=targets,
                command=display_command,
                timestamp=timestamp,
                duration=duration,
                success=False,
                raw_output=partial.strip(),
                error_message=f"Scan timed out after {self.timeout} seconds.",
            )

        except subprocess.CalledProcessError as exc:
            duration = round(time.perf_counter() - start_time, 2)
            stderr = (exc.stderr or "").strip()
            logger.error(f"Scan failed (exit code {exc.returncode}): {stderr}")

            hint = stderr or f"Nmap exited with status code {exc.returncode}."
            if "requires root" in stderr.lower() or "privileged" in stderr.lower():
                hint += " (Tip: Re-run NmapEngine with sudo or Administrator privileges.)"

            return ScanResult(
                scanner_name=self.name,
                description=self.description,
                target_label=label,
                targets=targets,
                command=display_command,
                timestamp=timestamp,
                duration=duration,
                success=False,
                raw_output=(exc.stdout or "").strip(),
                error_message=hint,
            )

        except FileNotFoundError:
            logger.error("Nmap binary not found on system PATH.")
            return ScanResult(
                scanner_name=self.name,
                description=self.description,
                target_label=label,
                targets=targets,
                command=display_command,
                timestamp=timestamp,
                duration=0.0,
                success=False,
                error_message="Nmap executable not found. Ensure Nmap is installed and added to PATH.",
            )

        except PermissionError:
            logger.warning("Permission denied executing Nmap.")
            return ScanResult(
                scanner_name=self.name,
                description=self.description,
                target_label=label,
                targets=targets,
                command=display_command,
                timestamp=timestamp,
                duration=0.0,
                success=False,
                error_message="Permission denied. Some scan types require root or Administrator privileges.",
            )

        except Exception as exc:
            duration = round(time.perf_counter() - start_time, 2)
            logger.critical(f"Unexpected scanner error: {exc}")
            return ScanResult(
                scanner_name=self.name,
                description=self.description,
                target_label=label,
                targets=targets,
                command=display_command,
                timestamp=timestamp,
                duration=duration,
                success=False,
                error_message=f"Unexpected error: {exc}",
            )

        finally:
            if os.path.exists(xml_path):
                try:
                    os.remove(xml_path)
                except OSError:
                    pass