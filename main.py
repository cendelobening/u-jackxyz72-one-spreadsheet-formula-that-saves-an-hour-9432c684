import os
import tempfile

ENTRY = """Paid total per supplier for one month (Sheets & Excel)

Paste in G2, drag down beside suppliers in F:
=SUMIFS(C:C,B:B,$F2,A:A,">="&DATE(2026,1,1),A:A,"<"&DATE(2026,2,1),D:D,"Paid")

Example (A Date | B Supplier | C Amount | D Status):
2026-01-05 | Acme | 120 | Paid
2026-01-20 | Acme | 80 | Paid
2026-01-21 | Acme | 50 | Pending
2026-02-02 | Acme | 999 | Paid
2026-01-10 | Beta | 40 | Paid
F2=Acme -> G2=200 (Acme + Paid + January only: 120+80)

When: month-end close over thousands of ledger rows - one drag replaces filtering and hand-adding each supplier; whole columns absorb new rows.

Error checklist:
- 0/too low: text amounts like "$120" are ignored - store amounts as numbers.
- Text dates never match - use real dates; "<1 Feb" catches 31 Jan with times.
- "Acme " (trailing space) does not match "Acme" - trim supplier names.
- Keep the formula out of columns A:D, or it refers to itself; G is safe.
- Blank F2 returns 0 silently - check the supplier cell first.
"""

REQUIRED = ("=SUMIFS(", "Example", "When:", "Error checklist:", "G2=200")


def build_entry():
    text = ENTRY.strip("\n") + "\n"
    missing = [part for part in REQUIRED if part not in text]
    if missing or not text.strip():
        raise ValueError("entry incomplete: %r" % (missing,))
    if not 1 <= len(text) <= 1000:
        raise ValueError("entry length out of range: %d" % len(text))
    return text


def main():
    data = build_entry().encode("utf-8")
    if len(data.decode("utf-8")) > 1000:
        raise ValueError("entry too long after encoding")
    os.makedirs("/output", exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir="/output", prefix=".entry-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, "/output/entry.txt")
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


if __name__ == "__main__":
    main()
