from scans import REGISTRY as SCANNERS
from utils.exporter import export_html, export_markdown
from utils.logs_config import get_logger
from utils.theme import Theme
from utils.ui import banner, clear_screen, print_menu, print_target_bar, render_scan_result
from utils.validator import TargetBundle, resolve_targets

logger = get_logger()


def prompt_for_target() -> TargetBundle | None:
    print(f"\n  {Theme.paint('Supported:', Theme.MUTED)} IPv4/IPv6, CIDR (192.168.1.0/24), Range (192.168.1.1-50), Domain, or path to .txt file")
    raw = input(f"  {Theme.paint('nmap-engine >', Theme.PRIMARY, bold=True)} Enter Target(s): ").strip()

    bundle, error = resolve_targets(raw)
    if error:
        print(f"  {Theme.paint('[!]', Theme.ERROR, bold=True)} {error}")
        return None

    logger.info(f"Active target updated: {bundle.label}")
    return bundle


def get_menu_choice(max_option: int) -> int | None:
    raw = input(f"  {Theme.paint('nmap-engine >', Theme.PRIMARY, bold=True)} Select an option [1-{max_option}]: ").strip()

    if not raw.isdigit():
        print(f"  {Theme.paint('[!]', Theme.ERROR, bold=True)} '{raw}' is not a valid number.")
        return None

    choice = int(raw)
    if not (1 <= choice <= max_option):
        print(f"  {Theme.paint('[!]', Theme.ERROR, bold=True)} Enter a number between 1 and {max_option}.")
        return None

    return choice


def post_scan_actions(scanner, bundle: TargetBundle, result):
    while True:
        print(
            f"  {Theme.paint('[H]', Theme.PRIMARY, bold=True)} Export HTML  "
            f"{Theme.paint('[M]', Theme.PRIMARY, bold=True)} Export Markdown   "
            f"{Theme.paint('[R]', Theme.ACCENT, bold=True)} Re-run Scan   "
            f"{Theme.paint('[Enter]', Theme.MUTED, bold=True)} Main Menu"
        )
        action = input(f"  {Theme.paint('action >', Theme.PRIMARY, bold=True)} ").strip().lower()

        if action == "":
            break
        elif action == "h":
            path = export_html(result)
            print(f"  {Theme.paint('[+]', Theme.SUCCESS, bold=True)} HTML report saved to: {Theme.paint(path, Theme.ACCENT)}\n")
            logger.info(f"Exported HTML report: {path}")
        elif action == "m":
            path = export_markdown(result)
            print(f"  {Theme.paint('[+]', Theme.SUCCESS, bold=True)} Markdown report saved to: {Theme.paint(path, Theme.ACCENT)}\n")
            logger.info(f"Exported Markdown report: {path}")
        elif action == "r":
            print(f"\n  {Theme.paint('[*]', Theme.ACCENT, bold=True)} Re-running {scanner.name} against '{bundle.label}'...\n")
            result = scanner.run(bundle.targets, bundle.label)
            if result.success:
                render_scan_result(result)
            else:
                print(f"\n  {Theme.paint('[-]', Theme.ERROR, bold=True)} {result.error_message}\n")
        else:
            print(f"  {Theme.paint('[!]', Theme.WARNING)} Invalid option. Choose H, M, R, or press Enter.\n")


def run_framework():
    first_load = True
    current_bundle: TargetBundle | None = None
    change_target_opt = len(SCANNERS) + 1
    exit_opt = len(SCANNERS) + 2

    while True:
        clear_screen()
        if first_load:
            banner()
            first_load = False

        print_target_bar(current_bundle.label if current_bundle else None)
        print_menu()

        choice = get_menu_choice(exit_opt)
        if choice is None:
            input(f"\n  {Theme.paint('Press Enter to try again...', Theme.MUTED)}")
            continue

        if choice == exit_opt:
            print(f"\n  {Theme.paint('[+] Exiting NmapEngine gracefully. Goodbye.', Theme.PRIMARY, bold=True)}\n")
            logger.info("Exiting NmapEngine framework gracefully.")
            break

        if choice == change_target_opt:
            new_bundle = prompt_for_target()
            if new_bundle:
                current_bundle = new_bundle
                print(f"  {Theme.paint('[+]', Theme.SUCCESS, bold=True)} Target locked: {Theme.paint(current_bundle.label, Theme.ACCENT)}")
            input(f"\n  {Theme.paint('Press Enter to return to menu...', Theme.MUTED)}")
            continue

        if current_bundle is None:
            current_bundle = prompt_for_target()
            if current_bundle is None:
                input(f"\n  {Theme.paint('Press Enter to return to menu...', Theme.MUTED)}")
                continue

        scanner = SCANNERS[choice - 1]
        print(f"\n  {Theme.paint('[*]', Theme.ACCENT, bold=True)} Running {Theme.paint(scanner.name, Theme.TEXT, bold=True)} against '{current_bundle.label}'...")
        print(f"  {Theme.paint('    (Press Ctrl+C at any time to abort this scan)', Theme.MUTED)}\n")
        logger.info(f"Running {scanner.name} against '{current_bundle.label}'")

        result = scanner.run(current_bundle.targets, current_bundle.label)

        if result.success:
            logger.info(f"Scan completed: {scanner.name} ({result.duration}s)")
            render_scan_result(result)
            post_scan_actions(scanner, current_bundle, result)
        else:
            print(f"\n  {Theme.paint('[-]', Theme.ERROR, bold=True)} {result.error_message}")
            if result.raw_output:
                print(f"\n{result.raw_output}")
            logger.error(f"Scan failed ({scanner.name}): {result.error_message}")
            input(f"\n  {Theme.paint('Press Enter to return to menu...', Theme.MUTED)}")


def main():
    try:
        run_framework()
    except KeyboardInterrupt:
        print(f"\n\n  {Theme.paint('[!] Interrupted by user. Exiting NmapEngine gracefully.', Theme.WARNING, bold=True)}\n")
        logger.info("NmapEngine terminated via KeyboardInterrupt.")


if __name__ == "__main__":
    main()