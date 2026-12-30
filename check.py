"""Check message templates for unexpected Unicode and SMS segment overruns."""

import argparse
import csv
import os
import re
import sys
from pathlib import Path

BASIC = set(
    "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà"
)
EXT = set("\f^{}\\[~]|€")


def check(path):
    for i, row in enumerate(records(path), 2):
        message = row["text"]
        budget = row.get("max_segments", "1")
        mode = row.get("encoding", "gsm7")
        if (
            not message
            or not re.fullmatch("[1-9][0-9]{0,4}", budget)
            or mode not in {"gsm7", "auto"}
        ):
            yield f"Row {i}: invalid message or policy"
            continue
        gsm = set(message) <= BASIC | EXT
        single, multi = (160, 153) if gsm else (70, 67)
        widths = [1 + int(c in EXT if gsm else ord(c) > 65535) for c in message]
        units = sum(widths)
        used = 0
        segments = 1
        for width in widths:
            if used + width > (single if units <= single else multi):
                segments += 1
                used = 0
            used += width
        label = "GSM-7" if gsm else "UCS-2"
        print(f"Row {i}: {label} units={units} segments={segments}")
        if not gsm and mode == "gsm7":
            offset = next(n for n, c in enumerate(message, 1) if c not in BASIC | EXT)
            yield f"Row {i}: non-GSM character at position {offset}"
        if segments > int(budget):
            yield f"Row {i}: segment budget exceeded"


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        fields = reader.fieldnames
        if not fields or len(set(fields)) != len(fields):
            raise ValueError
        found = False
        for row in reader:
            if None in row or None in row.values():
                raise ValueError
            found = True
            yield row
        if not found:
            raise ValueError


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)

    args = parser.parse_args()
    errors = 0
    try:
        for issue in check(args.path):
            errors += 1
            print("Error:", issue)
    except (OSError, ValueError, csv.Error, KeyError, RecursionError) as error:
        print("Cannot process input:", type(error).__name__)
        errors += 1
    print(f"Findings: {errors}")
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print(f"errors={errors}", file=output)
    sys.exit(int(bool(errors)))
