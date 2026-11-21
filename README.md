# Tender Submission Checklist

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Generic checklist for a government tender submission — eligibility, documents, EMD/bid security, submission and deadlines — with tick-off, progress % per category, and local save. **Estimate only — verify with your CA / contract.**

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules (verified 11 Nov 2026)

- Content is generic checklist headings only. No tender-specific rule is invented: EMD amount, eligibility criteria, document formats and deadlines always come from the user's own tender document.
- Progress % = ticked items / 19 total items x 100, also shown per category.
- Nothing is uploaded; progress is saved locally on this machine only.