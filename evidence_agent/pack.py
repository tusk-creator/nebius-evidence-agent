"""Evidence pack rendering: Markdown + self-contained HTML."""

from __future__ import annotations

import html


def render_markdown(pack: dict) -> str:
    lines = [
        "# Evidence Pack",
        "",
        f"**Question:** {pack['question']}",
        f"**Mode:** {pack['mode']} · **Model:** {pack['model']} · "
        f"**Groundedness:** {pack['groundedness']:.3f} · "
        f"**Total:** {pack['total_ms']} ms",
        f"**Pack SHA-256:** `{pack['pack_sha256']}`",
        "",
        "## Answer (supported claims only)",
        "",
        pack["answer"],
        "",
        "## Claim-by-claim verdicts",
        "",
    ]
    if pack["claims"]:
        for i, v in enumerate(pack["claims"], 1):
            mark = "SUPPORTED" if v["verdict"] == "supported" else "UNSUPPORTED"
            lines.append(f"{i}. **[{mark}]** {v['claim']}")
            lines.append(
                f"   - support {v['support_score']:.3f} · numbers_ok={v['numbers_ok']}"
            )
            if v["quote"]:
                lines.append(f"   - quote: \"{v['quote']}\"")
            if v["source_url"]:
                lines.append(f"   - source: [{v['source_title']}]({v['source_url']})")
    else:
        lines.append("_No claims were produced._")
    lines += ["", "## Failure log (published, not hidden)", ""]
    if pack["failure_log"]:
        lines += [f"- {entry}" for entry in pack["failure_log"]]
    else:
        lines.append("- none")
    lines += ["", "## Sources", ""]
    for i, s in enumerate(pack["sources"], 1):
        lines.append(f"{i}. [{s['title']}]({s['url']})")
    lines += ["", "## Trace", ""]
    for step in pack["trace"]:
        lines.append(f"- {step['step']}: {step['ms']} ms")
    lines.append("")
    return "\n".join(lines)


def render_html(pack: dict) -> str:
    esc = html.escape
    claim_rows = []
    for v in pack["claims"]:
        cls = "ok" if v["verdict"] == "supported" else "bad"
        claim_rows.append(
            f'<li class="{cls}"><strong>{esc(v["verdict"].upper())}</strong> '
            f'{esc(v["claim"])}<br><small>support {v["support_score"]:.3f} · '
            f'quote: “{esc(v["quote"])}” · '
            f'<a href="{esc(v["source_url"])}">{esc(v["source_title"])}</a></small></li>'
        )
    failures = "".join(f"<li>{esc(f)}</li>" for f in pack["failure_log"]) or "<li>none</li>"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Evidence Pack — {esc(pack['question'][:60])}</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:860px;margin:2rem auto;padding:0 1rem;line-height:1.55}}
.ok{{border-left:4px solid #1a9850;padding:.4rem .8rem;margin:.4rem 0;background:#f2fbf5}}
.bad{{border-left:4px solid #d64545;padding:.4rem .8rem;margin:.4rem 0;background:#fdf3f3}}
code{{background:#eee;padding:.1rem .3rem;border-radius:4px}}
</style></head><body>
<h1>Evidence Pack</h1>
<p><strong>Question:</strong> {esc(pack['question'])}<br>
<strong>Mode:</strong> {esc(pack['mode'])} · <strong>Model:</strong> {esc(str(pack['model']))} ·
<strong>Groundedness:</strong> {pack['groundedness']:.3f}</p>
<h2>Answer (supported claims only)</h2><p>{esc(pack['answer'])}</p>
<h2>Claim-by-claim verdicts</h2><ul>{''.join(claim_rows)}</ul>
<h2>Failure log (published, not hidden)</h2><ul>{failures}</ul>
<p><small>Pack SHA-256 <code>{esc(pack['pack_sha256'])}</code></small></p>
</body></html>
"""
