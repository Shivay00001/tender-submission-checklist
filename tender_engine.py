#!/usr/bin/env python3
"""Tender Submission Checklist — item #212.

Generic checklist only: the items are standard, commonly-used
checklist headings for a small business. No tender/contract-specific
rule is invented — amounts, dates and eligibility conditions always
come from the user's own tender document / contract. Tick-off +
progress, saved locally. See README.
"""

def _num(value, field, minimum=None, maximum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    if maximum is not None and n > maximum:
        raise ValueError("%s must be <= %s" % (field, maximum))
    return n

def _inr(n):
    return "{:,.2f}".format(n)

def _opt_num(payload, field, default, minimum=None, maximum=None):
    v = payload.get(field, None)
    if v is None or v == "":
        return default
    return _num(v, field, minimum=minimum, maximum=maximum)

ITEMS = [{'id': 't01', 'category': 'Eligibility', 'item': 'Registered business entity (as required by the tender)'}, {'id': 't02', 'category': 'Eligibility', 'item': "Meets the tender's turnover / experience criteria (check the tender document)"}, {'id': 't03', 'category': 'Eligibility', 'item': 'Not blacklisted / debarred — declaration ready'}, {'id': 't04', 'category': 'Eligibility', 'item': 'GST registration valid and quoted correctly'}, {'id': 't05', 'category': 'Eligibility', 'item': 'PAN and bank details ready'}, {'id': 't06', 'category': 'Documents', 'item': 'Tender document downloaded and read in full, including corrigenda'}, {'id': 't07', 'category': 'Documents', 'item': 'Technical bid documents prepared and signed where required'}, {'id': 't08', 'category': 'Documents', 'item': 'Financial bid / BOQ filled in the required format'}, {'id': 't09', 'category': 'Documents', 'item': 'Past work / experience certificates attached'}, {'id': 't10', 'category': 'Documents', 'item': 'Authorisation letter / power of attorney (if bidding through a representative)'}, {'id': 't11', 'category': 'EMD & bid security', 'item': 'EMD amount and payment mode confirmed from the tender document'}, {'id': 't12', 'category': 'EMD & bid security', 'item': 'EMD paid (DD / online / bank guarantee as specified) and proof attached'}, {'id': 't13', 'category': 'EMD & bid security', 'item': 'Bid validity period noted (offer stays open as required)'}, {'id': 't14', 'category': 'Submission', 'item': 'Bid submitted in the required mode (online portal / sealed cover)'}, {'id': 't15', 'category': 'Submission', 'item': 'All pages signed and stamped where the tender asks for it'}, {'id': 't16', 'category': 'Submission', 'item': 'Submission acknowledgement / receipt saved'}, {'id': 't17', 'category': 'Deadlines', 'item': 'Last date & time for submission noted in calendar'}, {'id': 't18', 'category': 'Deadlines', 'item': 'Pre-bid meeting date noted (if any) and queries sent before its deadline'}, {'id': 't19', 'category': 'Deadlines', 'item': 'Bid-opening date & time noted'}]
IDS = {it["id"] for it in ITEMS}

def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    name = str(payload.get("name", "") or "").strip()[:200]
    checked = payload.get("checked", {})
    if isinstance(checked, list):
        checked = {str(x): True for x in checked}
    if not isinstance(checked, dict):
        raise ValueError("checked must be an object {item_id: true/false} or a list of item ids")
    unknown = [k for k in checked if k not in IDS]
    if unknown:
        raise ValueError("unknown checklist item(s): %s" % ", ".join(sorted(unknown)))
    done = {it["id"]: bool(checked.get(it["id"], False)) for it in ITEMS}
    extra = {}
    for k in ("deadline", "notes"):
        if payload.get(k) not in (None, ""):
            extra[k] = str(payload.get(k))[:500]
    return {"name": name, "checked": done, "extra": extra}

def build(inp):
    total = len(ITEMS)
    done_n = sum(1 for v in inp["checked"].values() if v)
    pct = round(done_n / total * 100, 1) if total else 0.0
    cats = {}
    for it in ITEMS:
        c = cats.setdefault(it["category"], {"total": 0, "done": 0})
        c["total"] += 1
        if inp["checked"][it["id"]]:
            c["done"] += 1
    by_category = [{"category": k, "done": v["done"], "total": v["total"],
                    "pct": round(v["done"] / v["total"] * 100, 1)} for k, v in cats.items()]
    missing = [it for it in ITEMS if not inp["checked"][it["id"]]]
    title_name = inp["name"] or "Untitled checklist"
    return {
        "title": "%s — %d/%d done (%.1f%%)" % (title_name, done_n, total, pct),
        "inputs": {"name": inp["name"], "checked": inp["checked"], "extra": inp["extra"]},
        "name": inp["name"], "done": done_n, "total": total, "pct": pct,
        "by_category": by_category,
        "missing": [{"id": it["id"], "category": it["category"], "item": it["item"]} for it in missing],
        "items": [{"id": it["id"], "category": it["category"], "item": it["item"],
                   "done": inp["checked"][it["id"]]} for it in ITEMS],
        "breakdown": ["%s: %d/%d (%.1f%%)" % (c["category"], c["done"], c["total"], c["pct"]) for c in by_category] +
                     (["Still open: %s" % ", ".join(it["item"] for it in missing)] if missing else ["All items ticked."]),
        "footnotes": [
            "Generic checklist — always check the actual tender document / your own records for the binding requirements.",
            "Progress is saved locally on this machine only; nothing is uploaded.",
        ],
    }

def export_text(result, fmt):
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"]); lines.append("")
        for c in result["by_category"]:
            lines.append("- **%s:** %d/%d (%.1f%%)" % (c["category"], c["done"], c["total"], c["pct"]))
        lines.append("")
        lines.append("## Items")
        for it in result["items"]:
            lines.append("- [%s] %s — %s" % ("x" if it["done"] else " ", it["category"], it["item"]))
        lines.append("")
        lines.append("## Notes")
        for f in result["footnotes"]:
            lines.append("- " + f)
    else:
        lines.append(result["title"])
        for c in result["by_category"]:
            lines.append("%s: %d/%d (%.1f%%)" % (c["category"], c["done"], c["total"], c["pct"]))
        lines.append("")
        for it in result["items"]:
            lines.append("[%s] %s — %s" % ("x" if it["done"] else " ", it["category"], it["item"]))
        lines.append("")
        for f in result["footnotes"]:
            lines.append("- " + f)
    return "\n".join(lines) + "\n"
