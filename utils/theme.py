import os
import sys


def _supports_color() -> bool:
    if os.name == "nt":
        os.system("")  # Enables ANSI escape sequences in Windows terminals
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


class Theme:
    ENABLED = _supports_color()

    PRIMARY = (255, 165, 0)     # Signature NmapEngine Amber
    ACCENT = (0, 210, 230)      # Cyan for commands & active data
    SUCCESS = (75, 210, 115)    # Green for open ports & success
    WARNING = (255, 200, 60)    # Gold for filtered ports & notices
    ERROR = (245, 85, 85)       # Red for errors & closed states
    MUTED = (150, 155, 165)     # Gray for borders & labels
    TEXT = (240, 242, 245)      # Clean off-white

    BOLD = "\033[1m"
    RESET = "\033[0m"

    @classmethod
    def paint(cls, text: str, rgb: tuple[int, int, int], bold: bool = False) -> str:
        if not cls.ENABLED:
            return str(text)
        r, g, b = rgb
        prefix = f"{cls.BOLD}\033[38;2;{r};{g};{b}m" if bold else f"\033[38;2;{r};{g};{b}m"
        return f"{prefix}{text}{cls.RESET}"