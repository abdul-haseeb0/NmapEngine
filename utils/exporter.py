import html
import os
import re
from datetime import datetime
from core.base_scanner import ScanResult


def _build_filepath(result: ScanResult, extension: str, output_dir: str = "reports") -> str:
    os.makedirs(output_dir, exist_ok=True)
    safe_target = re.sub(r"[^a-zA-Z0-9._-]+", "_", result.targets[0])[:30]
    safe_module = re.sub(r"[^a-zA-Z0-9._-]+", "_", result.scanner_name.lower())
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"nmap_engine_{safe_target}_{safe_module}_{stamp}.{extension}"
    return os.path.join(output_dir, filename)


def export_markdown(result: ScanResult, output_dir: str = "reports") -> str:
    filepath = _build_filepath(result, "md", output_dir)

    lines = [
        f"# NMAP ENGINE — {result.scanner_name}",
        "> **Network Intelligence Suite** | Automated Recon & Security Report",
        "",
        "## Scan Overview",
        "| Field | Value |",
        "| :--- | :--- |",
        f"| **Module** | {result.scanner_name} |",
        f"| **Description** | {result.description} |",
        f"| **Target** | `{result.target_label}` |",
        f"| **Command** | `{result.command}` |",
        f"| **Timestamp** | {result.timestamp} |",
        f"| **Duration** | {result.duration}s |",
        "",
        "## Discovered Hosts & Services",
    ]

    if not result.hosts:
        lines.append("_No structured host entries parsed. Refer to the raw Nmap output below._\n")
    else:
        for host in result.hosts:
            title = f"{host.address} ({host.hostname})" if host.hostname else host.address
            lines.append(f"### Host: `{title}` — Status: **{host.status.upper()}**")
            if host.mac:
                lines.append(f"- **MAC Address:** `{host.mac}` {f'({host.vendor})' if host.vendor else ''}")
            if host.os_matches:
                lines.append(f"- **OS Detection:** {', '.join(host.os_matches)}")
            lines.append("")

            if host.ports:
                lines.extend([
                    "| Port | State | Service | Version |",
                    "| :--- | :--- | :--- | :--- |",
                ])
                for p in host.ports:
                    ver = p.version or "-"
                    lines.append(f"| `{p.port}/{p.protocol}` | **{p.state}** | {p.service} | {ver} |")
                lines.append("")

                for p in host.ports:
                    for sid, sout in p.scripts:
                        lines.extend([
                            f"**Port `{p.port}/{p.protocol}` — NSE Script `{sid}`:**",
                            "```text",
                            sout,
                            "```",
                            "",
                        ])

            if host.host_scripts:
                lines.append("#### Host NSE Scripts")
                for sid, sout in host.host_scripts:
                    lines.extend([
                        f"**`{sid}`:**",
                        "```text",
                        sout,
                        "```",
                        "",
                    ])

    lines.extend([
        "## Complete Raw Nmap Output",
        "```text",
        result.raw_output or "No raw output captured.",
        "```",
        "",
    ])

    with open(filepath, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))

    return filepath


def export_html(result: ScanResult, output_dir: str = "reports") -> str:
    filepath = _build_filepath(result, "html", output_dir)

    total_hosts = len(result.hosts)
    open_ports = sum(
        1 for h in result.hosts for p in h.ports if "open" in p.state.lower() and "filtered" not in p.state.lower()
    )

    host_blocks = []
    if not result.hosts:
        host_blocks.append('<p class="muted">No structured host entries parsed. See full raw console output below.</p>')
    else:
        for host in result.hosts:
            title = f"{host.address} ({host.hostname})" if host.hostname else host.address
            status_cls = "badge-open" if host.status == "up" else "badge-closed"

            meta_items = []
            if host.mac:
                vendor_str = f" ({html.escape(host.vendor)})" if host.vendor else ""
                meta_items.append(f"<span><strong>MAC:</strong> {html.escape(host.mac)}{vendor_str}</span>")
            if host.os_matches:
                meta_items.append(f"<span><strong>OS Guess:</strong> {html.escape(', '.join(host.os_matches))}</span>")
            meta_html = f'<div class="host-meta">{" &bull; ".join(meta_items)}</div>' if meta_items else ""

            rows = []
            script_blocks = []
            for p in host.ports:
                st = p.state.lower()
                badge = "badge-open" if ("open" in st and "filtered" not in st) else ("badge-filtered" if "filtered" in st else "badge-closed")
                rows.append(
                    f"<tr>"
                    f"<td><code>{html.escape(p.port)}/{html.escape(p.protocol)}</code></td>"
                    f"<td><span class='badge {badge}'>{html.escape(p.state.upper())}</span></td>"
                    f"<td>{html.escape(p.service)}</td>"
                    f"<td>{html.escape(p.version or '-')}</td>"
                    f"</tr>"
                )
                for sid, sout in p.scripts:
                    script_blocks.append(
                        f"<div class='script-box'>"
                        f"<div class='script-title'>Port {html.escape(p.port)}/{html.escape(p.protocol)} &rarr; {html.escape(sid)}</div>"
                        f"<pre>{html.escape(sout)}</pre>"
                        f"</div>"
                    )

            for sid, sout in host.host_scripts:
                script_blocks.append(
                    f"<div class='script-box'>"
                    f"<div class='script-title'>Host Script &rarr; {html.escape(sid)}</div>"
                    f"<pre>{html.escape(sout)}</pre>"
                    f"</div>"
                )

            table_html = (
                "<table><thead><tr><th>Port</th><th>State</th><th>Service</th><th>Version</th></tr></thead>"
                f"<tbody>{''.join(rows)}</tbody></table>"
                if rows
                else '<p class="muted">No open or filtered ports reported on this host.</p>'
            )

            host_blocks.append(
                f"<div class='card host-card'>"
                f"<div class='host-header'>"
                f"<h3>{html.escape(title)}</h3>"
                f"<span class='badge {status_cls}'>{html.escape(host.status.upper())}</span>"
                f"</div>"
                f"{meta_html}"
                f"{table_html}"
                f"{''.join(script_blocks)}"
                f"</div>"
            )

    page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>NMAP ENGINE — {html.escape(result.scanner_name)}</title>
<style>
  :root {{
    --bg: #0d1117;
    --card: #161b22;
    --border: #30363d;
    --amber: #ff9e14;
    --cyan: #38bdf8;
    --text: #e6edf3;
    --muted: #8b949e;
    --green: #2ea043;
    --yellow: #d29922;
    --red: #f85149;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    padding: 32px 20px;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    line-height: 1.5;
  }}
  .container {{ max-width: 1050px; margin: 0 auto; }}
  .brand-header {{
    border-left: 4px solid var(--amber);
    padding-left: 18px;
    margin-bottom: 28px;
  }}
  .brand-title {{
    margin: 0;
    font-size: 1.8rem;
    letter-spacing: 2px;
    color: var(--amber);
  }}
  .brand-sub {{ margin: 4px 0 0; color: var(--muted); font-size: 0.95rem; }}
  .stats-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 14px;
    margin-bottom: 22px;
  }}
  .card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 18px;
    margin-bottom: 18px;
  }}
  .stat-label {{ font-size: 0.78rem; text-transform: uppercase; color: var(--muted); }}
  .stat-val {{ font-size: 1.2rem; font-weight: 600; margin-top: 4px; color: var(--text); }}
  .cmd-bar {{
    background: #090c10;
    border: 1px solid var(--border);
    padding: 12px 16px;
    border-radius: 6px;
    font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
    color: var(--cyan);
    margin-bottom: 24px;
    overflow-x: auto;
  }}
  .host-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid var(--border);
    padding-bottom: 10px;
    margin-bottom: 12px;
  }}
  .host-header h3 {{ margin: 0; color: var(--amber); }}
  .host-meta {{ font-size: 0.9rem; color: var(--muted); margin-bottom: 14px; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 8px; }}
  th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid var(--border); }}
  th {{ color: var(--muted); font-size: 0.82rem; text-transform: uppercase; }}
  code {{ font-family: ui-monospace, SFMono-Regular, Consolas, monospace; color: var(--cyan); }}
  .badge {{
    display: inline-block;
    padding: 2px 9px;
    border-radius: 12px;
    font-size: 0.75rem;
    font-weight: 700;
  }}
  .badge-open {{ background: rgba(46, 160, 67, 0.2); color: #56d364; border: 1px solid var(--green); }}
  .badge-filtered {{ background: rgba(210, 153, 34, 0.2); color: #e3b341; border: 1px solid var(--yellow); }}
  .badge-closed {{ background: rgba(248, 81, 73, 0.2); color: #ff7b72; border: 1px solid var(--red); }}
  .script-box {{
    margin-top: 14px;
    background: #0d1117;
    border-left: 3px solid var(--amber);
    padding: 10px 14px;
    border-radius: 4px;
  }}
  .script-title {{ font-size: 0.85rem; font-weight: 600; color: var(--amber); margin-bottom: 6px; }}
  pre {{
    margin: 0;
    font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
    font-size: 0.85rem;
    white-space: pre-wrap;
    color: var(--text);
  }}
  .muted {{ color: var(--muted); }}
  .footer {{ text-align: center; color: var(--muted); font-size: 0.82rem; margin-top: 30px; }}
</style>
</head>
<body>
<div class="container">
  <div class="brand-header">
    <h1 class="brand-title">NMAP ENGINE</h1>
    <p class="brand-sub">Network Intelligence Suite &bull; {html.escape(result.scanner_name)} Report</p>
  </div>

  <div class="stats-grid">
    <div class="card"><div class="stat-label">Target</div><div class="stat-val">{html.escape(result.target_label)}</div></div>
    <div class="card"><div class="stat-label">Hosts Discovered</div><div class="stat-val">{total_hosts}</div></div>
    <div class="card"><div class="stat-label">Open Ports</div><div class="stat-val">{open_ports}</div></div>
    <div class="card"><div class="stat-label">Duration</div><div class="stat-val">{result.duration}s</div></div>
  </div>

  <div class="cmd-bar">$ {html.escape(result.command)}</div>

  {''.join(host_blocks)}

  <div class="card">
    <h3 style="margin-top:0; color:var(--amber);">Complete Raw Nmap Console Output</h3>
    <pre>{html.escape(result.raw_output or 'No raw output captured.')}</pre>
  </div>

  <div class="footer">Generated by NmapEngine on {html.escape(result.timestamp)}</div>
</div>
</body>
</html>
"""

    with open(filepath, "w", encoding="utf-8") as handle:
        handle.write(page_html)

    return filepath