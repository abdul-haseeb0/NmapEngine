from core.base_scanner import ScanResult
from scans import REGISTRY as SCANNERS
from utils.theme import Theme


def clear_screen():
    print("\033[H\033[J", end="")


def banner():
    print("\n")
    banner_lines = [
        "███╗   ██╗███╗   ███╗ █████╗ ██████╗    ███████╗███╗   ██╗ ██████╗ ██╗███╗   ██╗███████╗",
        "████╗  ██║████╗ ████║██╔══██╗██╔══██╗   ██╔════╝████╗  ██║██╔════╝ ██║████╗  ██║██╔════╝",
        "██╔██╗ ██║██╔████╔██║███████║██████╔╝   █████╗  ██╔██╗ ██║██║  ███╗██║██╔██╗ ██║█████╗",
        "██║╚██╗██║██║╚██╔╝██║██╔══██║██╔═══╝    ██╔══╝  ██║╚██╗██║██║   ██║██║██║╚██╗██║██╔══╝",
        "██║ ╚████║██║ ╚═╝ ██║██║  ██║██║        ███████╗██║ ╚████║╚██████╔╝██║██║ ╚████║███████╗",
        "╚═╝  ╚═══╝╚═╝     ╚═╝╚═╝  ╚═╝╚═╝        ╚══════╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝╚═╝  ╚═══╝╚══════╝",
    ]

    colors = [
        (180, 90, 0),
        (200, 105, 0),
        (220, 120, 0),
        (235, 140, 0),
        (250, 165, 0),
        (255, 190, 20),
    ]

    for line, rgb in zip(banner_lines, colors):
        print(Theme.paint(line, rgb))

    width = len(banner_lines[0])
    subtitle = "Network Intelligence Suite"
    print()
    print(Theme.paint(subtitle.center(width), Theme.MUTED))


def print_target_bar(target_label: str | None):
    divider = Theme.paint("  " + "=" * 62, Theme.MUTED)
    if target_label:
        status = Theme.paint(target_label, Theme.ACCENT, bold=True)
    else:
        status = Theme.paint("[None Set - You will be prompted before scanning]", Theme.WARNING)

    print(f"\n{divider}")
    print(f"  {Theme.paint('ACTIVE TARGET:', Theme.PRIMARY, bold=True)} {status}")
    print(divider)


def print_menu():
    change_opt = len(SCANNERS) + 1
    exit_opt = len(SCANNERS) + 2

    print(f"\n  {Theme.paint('AVAILABLE SCANNING MODULES', Theme.TEXT, bold=True)}")
    print(Theme.paint("  " + "-" * 62, Theme.MUTED))
    print()

    for i in range(0, len(SCANNERS), 2):
        num1 = Theme.paint(f"[{i + 1}]", Theme.PRIMARY, bold=True)
        scan1 = f"{num1} {SCANNERS[i].name}"

        if (i + 1) < len(SCANNERS):
            num2 = Theme.paint(f"[{i + 2}]", Theme.PRIMARY, bold=True)
            scan2 = f"{num2} {SCANNERS[i + 1].name}"
        else:
            scan2 = ""

        # Pad based on raw text length so ANSI codes don't skew alignment
        raw_len = len(f"[{i + 1}] {SCANNERS[i].name}")
        padding = " " * max(2, 30 - raw_len)
        print(f"  {scan1}{padding}|  {scan2}")

    print()
    print(Theme.paint("  " + "-" * 62, Theme.MUTED))
    print(f"  {Theme.paint(f'[{change_opt}]', Theme.ACCENT, bold=True)} Set / Change Target (IP, Domain, CIDR, or .txt file)")
    print(f"  {Theme.paint(f'[{exit_opt}]', Theme.ERROR, bold=True)} Exit Framework")
    print(Theme.paint("  " + "-" * 62, Theme.MUTED))
    print()


def _color_state(state: str) -> str:
    lowered = state.lower()
    if "open" in lowered and "filtered" not in lowered:
        return Theme.paint(f"{state:<14}", Theme.SUCCESS, bold=True)
    if "filtered" in lowered:
        return Theme.paint(f"{state:<14}", Theme.WARNING)
    return Theme.paint(f"{state:<14}", Theme.ERROR)


def render_scan_result(result: ScanResult):
    line = Theme.paint("=" * 68, Theme.MUTED)
    sub_line = Theme.paint("-" * 68, Theme.MUTED)

    print(f"\n{line}")
    print(f"  {Theme.paint('SCAN REPORT:', Theme.PRIMARY, bold=True)} {Theme.paint(result.scanner_name, Theme.TEXT, bold=True)}")
    print(line)
    print(f"  Target    : {Theme.paint(result.target_label, Theme.ACCENT)}")
    print(f"  Command   : {Theme.paint(result.command, Theme.MUTED)}")
    print(f"  Timestamp : {result.timestamp}  |  Duration: {result.duration}s")
    print(sub_line)

    if not result.hosts:
        print(Theme.paint("  [i] No active hosts parsed from XML output (see full output below).", Theme.WARNING))
    else:
        for host in result.hosts:
            title = f"{host.address} ({host.hostname})" if host.hostname else host.address
            state_badge = Theme.paint(host.status.upper(), Theme.SUCCESS if host.status == "up" else Theme.ERROR, bold=True)
            print(f"\n  {Theme.paint('HOST:', Theme.PRIMARY, bold=True)} {Theme.paint(title, Theme.TEXT, bold=True)}  [{state_badge}]")

            if host.mac:
                vendor_txt = f" ({host.vendor})" if host.vendor else ""
                print(f"  MAC       : {host.mac}{vendor_txt}")
            if host.os_matches:
                print(f"  OS Guess  : {', '.join(host.os_matches)}")

            if host.ports:
                print()
                header = f"  {'PORT':<12}{'STATE':<14}{'SERVICE':<18}{'VERSION'}"
                print(Theme.paint(header, Theme.MUTED, bold=True))
                print(f"  {'-' * 64}")

                for p in host.ports:
                    port_proto = f"{p.port}/{p.protocol}"
                    print(f"  {port_proto:<12}{_color_state(p.state)}{p.service:<18}{p.version}")

                    for script_id, script_out in p.scripts:
                        print(f"     {Theme.paint('|_ ' + script_id + ':', Theme.ACCENT)}")
                        for out_line in script_out.splitlines():
                            print(f"        {Theme.paint(out_line, Theme.MUTED)}")
            else:
                print(Theme.paint("  No open/filtered ports reported for this host.", Theme.MUTED))

            if host.host_scripts:
                print(f"\n  {Theme.paint('HOST NSE SCRIPTS:', Theme.ACCENT, bold=True)}")
                for script_id, script_out in host.host_scripts:
                    print(f"  {Theme.paint('[' + script_id + ']', Theme.PRIMARY)}")
                    for out_line in script_out.splitlines():
                        print(f"    {out_line}")

    if result.raw_output:
        print(f"\n{sub_line}")
        print(f"  {Theme.paint('COMPLETE RAW NMAP OUTPUT', Theme.PRIMARY, bold=True)}")
        print(sub_line)
        print(result.raw_output)

    print(f"{line}\n")