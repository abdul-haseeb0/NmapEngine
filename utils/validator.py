import ipaddress
import os
import re
from dataclasses import dataclass

HOSTNAME_REGEX = re.compile(
    r"^(?=.{1,253}$)(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$"
)
SAFE_CHARS_REGEX = re.compile(r"^[a-zA-Z0-9.:/-]+$")


@dataclass
class TargetBundle:
    label: str
    targets: list[str]


def _is_valid_octet_range(target: str) -> bool:
    parts = target.split(".")
    if len(parts) != 4:
        return False

    for part in parts:
        if "-" in part:
            bounds = part.split("-")
            if len(bounds) != 2 or not all(b.isdigit() for b in bounds):
                return False
            start, end = int(bounds[0]), int(bounds[1])
            if not (0 <= start <= end <= 255):
                return False
        else:
            if not part.isdigit() or not (0 <= int(part) <= 255):
                return False

    return True


def is_valid_single_target(target: str) -> bool:
    if not target or target.startswith("-"):
        return False

    if not SAFE_CHARS_REGEX.match(target):
        return False

    if target.lower() == "localhost":
        return True

    try:
        ipaddress.ip_network(target, strict=False)
        return True
    except ValueError:
        pass

    if _is_valid_octet_range(target):
        return True

    return bool(HOSTNAME_REGEX.match(target))


def _deduplicate(items: list[str]) -> list[str]:
    seen = set()
    unique = []
    for item in items:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique


def resolve_targets(raw_input: str) -> tuple[TargetBundle | None, str | None]:
    cleaned = raw_input.strip().strip('"').strip("'")
    if not cleaned:
        return None, "Target input cannot be empty."

    # Handle .txt host list files
    if cleaned.lower().endswith(".txt"):
        if not os.path.isfile(cleaned):
            return None, f"Target file not found: '{cleaned}'"

        targets = []
        try:
            with open(cleaned, "r", encoding="utf-8") as handle:
                for line_num, raw_line in enumerate(handle, start=1):
                    line = raw_line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if not is_valid_single_target(line):
                        return None, f"Invalid target on line {line_num} of '{cleaned}': '{line}'"
                    targets.append(line)
        except OSError as exc:
            return None, f"Could not read target file: {exc}"

        targets = _deduplicate(targets)
        if not targets:
            return None, f"No valid hosts found inside '{cleaned}'."

        filename = os.path.basename(cleaned)
        return TargetBundle(label=f"{filename} ({len(targets)} hosts)", targets=targets), None

    # Handle single or space/comma-separated targets
    tokens = [t.strip() for t in re.split(r"[\s,]+", cleaned) if t.strip()]
    for token in tokens:
        if not is_valid_single_target(token):
            return None, f"Invalid target format: '{token}'"

    targets = _deduplicate(tokens)
    label = targets[0] if len(targets) == 1 else f"{targets[0]} (+{len(targets) - 1} more)"
    return TargetBundle(label=label, targets=targets), None