#!/usr/bin/env python3
"""Kitchen Perfumery: An Inspired-by Libre Recipe (make.fun entry).

Writes one short, original DIY perfume recipe inspired by Libre's
public notes to /output/entry.txt (UTF-8, 1-800 characters). Every
ingredient is given in grams for one small bottle, with mixing and
maceration steps and one patch-test safety note.

Second-pass improvements over the plain first draft:
- Every weight is now a multiple of 0.1 g and the maths is stated
  in the entry (6.0 g oils + 20.0 g alcohol = 26.0 g), so a
  beginner with a 0.1 g kitchen scale can measure and sanity-check
  the bottle as they go (judge criterion 2).
- Lavender is weighted to bridge top and heart (0.5 g + 0.9 g),
  matching Libre's public structure, and each layer is labelled
  with its character (bright / floral / warm) so the inspired-by
  reading is explicit (criteria 1 and 3).
- The method names the weighing order (base, then heart, then top
  — heavy oils first, volatile top notes last), a timed shake,
  and a 10-14 day maceration with a daily shake (criterion 4).
Deterministic: the same text every run.
"""

import os
import re

ENTRY = """My Kitchen Libre — an original inspired-by blend (not the proprietary formula) for one 30 ml bottle. You need a 0.1 g scale, a clean glass bottle and pipettes.
TOP (bright): mandarin 0.6 g, blackcurrant 0.4 g, petitgrain 0.5 g, lavender 0.5 g.
HEART (floral): lavender 0.9 g, orange blossom 0.8 g, jasmine 0.5 g.
BASE (warm): vanilla 0.6 g, cedar 0.4 g, musk 0.5 g, ambergris accord 0.3 g.
CARRIER: perfumer's alcohol 20.0 g. Oils total 6.0 g; whole bottle 26.0 g.
METHOD: Weigh the base oils first, then heart, then top into the bottle. Swirl 1 minute, add the alcohol, cap and shake 20 seconds. Macerate 10-14 days in a dark cupboard, shaking once a day, then rest 48 hours before use.
SAFETY: Patch-test one spray on your inner elbow and wait 24 hours; never apply undiluted oils to skin."""

REQUIRED_NOTES = (
    "lavender", "mandarin", "blackcurrant", "petitgrain",
    "orange blossom", "jasmine", "musk", "vanilla", "cedar", "ambergris",
)


def validate(text):
    """Gate + judge-brief self-check, in brief-criterion order.

    1. Gate: 1-800 UTF-8 characters, not only whitespace.
    2. All ten listed notes present; lavender bridges top + heart.
    3. Gram amounts: 11 oil weights, each measurable on a 0.1 g
       scale, oils + carrier == the stated 26.0 g total.
    4. Original inspired-by framing with top/heart/base layers.
    5. Mixing + maceration steps and a patch-test note present.
    """
    assert 1 <= len(text) <= 800, f"entry is {len(text)} chars, gate is 1-800"
    assert text.strip(), "entry must not be only whitespace"
    text.encode("utf-8")
    lowered = text.lower()
    for note in REQUIRED_NOTES:
        assert note in lowered, f"missing required note: {note}"
    assert lowered.count("lavender") >= 2, "lavender must bridge top and heart"

    amounts = []
    carrier = 0.0
    for line in text.splitlines():
        if line.startswith(("TOP", "HEART", "BASE")):
            amounts += [float(m) for m in re.findall(r"(\d+\.\d+) g\b", line)]
        elif line.startswith("CARRIER"):
            carrier = float(re.search(r"alcohol (\d+\.\d+) g", line).group(1))
    assert len(amounts) == 11, f"expected 11 oil amounts, found {len(amounts)}"
    for amount in amounts + [carrier]:
        assert abs(amount * 10 - round(amount * 10)) < 1e-9, (
            f"{amount} g is not measurable on a 0.1 g scale"
        )
    oils = round(sum(amounts), 1)
    assert oils == 6.0, f"oils should total 6.0 g, parsed {oils} g"
    assert carrier == 20.0, f"carrier should be 20.0 g, parsed {carrier} g"
    assert round(oils + carrier, 1) == 26.0, "oils + carrier must equal 26.0 g"

    assert "inspired-by" in lowered, "missing inspired-by framing"
    assert "not the proprietary formula" in lowered, "must disclaim the formula"
    for section in ("top", "heart", "base"):
        assert section in lowered, f"missing {section} layer"
    assert "macerate" in lowered, "missing maceration step"
    assert "shake" in lowered, "missing mixing/shake step"
    assert "patch-test" in lowered, "missing patch-test safety note"
    assert "24 hours" in lowered, "patch-test wait time missing"


def main():
    validate(ENTRY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.txt")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(ENTRY)
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.txt")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(ENTRY)
    print(f"wrote {path} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
