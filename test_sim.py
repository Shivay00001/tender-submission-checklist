#!/usr/bin/env python3
"""Sim tests for Tender Submission Checklist (no server, no LLM).

Run: python3 test_sim.py
"""
import sys

import tender_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():

    r = tender_engine.build(tender_engine.parse_inputs({"name": "Test", "checked": {'t01': True, 't02': True, 't06': True}}))
    check("total 19", r["total"] == 19)
    check("done count", r["done"] == 3)
    check("pct", abs(r["pct"] - 15.8) < 0.1, str(r["pct"]))
    check("by_category sums", sum(c["total"] for c in r["by_category"]) == 19)
    check("missing count", len(r["missing"]) == 19 - r["done"])
    r = tender_engine.build(tender_engine.parse_inputs({"name": "Empty", "checked": {}}))
    check("empty 0pct", r["done"] == 0 and r["pct"] == 0.0)
    all_ids = [it["id"] for it in tender_engine.ITEMS]
    r = tender_engine.build(tender_engine.parse_inputs({"name": "All", "checked": {i: True for i in all_ids}}))
    check("all 100pct", r["pct"] == 100.0 and len(r["missing"]) == 0)
    r = tender_engine.build(tender_engine.parse_inputs({"checked": [all_ids[0]]}))
    check("list form 1 done", r["done"] == 1)
    for bad, why in [
            ({"checked": {"zzz": True}}, "unknown id"),
            ("not a dict", "non-dict"),
            ({"checked": "yes"}, "checked not dict/list"),
    ]:
        try:
            tender_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    r = tender_engine.build(tender_engine.parse_inputs({"name": "T", "checked": {all_ids[0]: True}}))
    md = tender_engine.export_text(r, "md")
    check("export md has tick", "[x]" in md, md[:200])
    check("export txt has pct", "%" in tender_engine.export_text(r, "txt"))

    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
