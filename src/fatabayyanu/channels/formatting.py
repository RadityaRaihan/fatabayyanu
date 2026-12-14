"""Format laporan analisis menjadi teks yang ramah dibaca (dipakai bot Telegram)."""

from __future__ import annotations

from html import escape


def percent(x: float | None) -> str:
    return "—" if x is None else f"{x * 100:.0f}%"


def report_to_html(report: dict) -> str:
    t = report["tabayyun"]
    lines = [
        f"<b>{escape(t['headline'])}</b>",
        f"Skor indikasi (terkalibrasi): <b>{percent(t['calibrated_score'])}</b>",
        "",
        escape(t["message"]),
        "",
        "<b>Rincian pemeriksaan:</b>",
    ]
    for m in report["modules"]:
        if not m["available"]:
            status = "tidak tersedia"
        elif m["score"] is None:
            status = "tanpa sinyal"
        else:
            status = percent(m["score"])
        lines.append(f"• <b>{escape(m['name'])}</b>: {status}\n  <i>{escape(m['explanation'][:220])}</i>")

    meta = next((m for m in report["modules"] if m["name"] == "Metadata Forensik"), None)
    if meta:
        d = meta["details"]
        lines += ["", "<b>Metadata forensik:</b>",
                  f"• SHA-256: <code>{d.get('sha256', '')[:16]}…</code>",
                  f"• Software: {escape(str(d.get('software') or '-'))}",
                  f"• Manifest C2PA: {'ada' if d.get('c2pa_manifest_present') else 'tidak ada'}"]

    if report.get("factcheck_claims"):
        lines += ["", "<b>Klaim serupa yang pernah diperiksa:</b>"]
        for c in report["factcheck_claims"][:3]:
            lines.append(f"• {escape(c['text'][:120])} — <i>{escape(c.get('rating') or '?')}</i> "
                         f"({escape(c.get('publisher') or '')})")

    lines += ["", escape(t["nudge"]), "", f"<i>{escape(report['disclaimer'])}</i>",
              f"<i>ID analisis: {report['analysis_id'][:12]} · {report['processing_ms']} ms</i>"]
    return "\n".join(lines)
