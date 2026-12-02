#!/usr/bin/env python3
"""One Pound, One Perfect Banana Cake.

Writes one complete classic banana cake recipe built on one pound
each of flour, butter, sugar, eggs and very ripe bananas to
``entry.txt`` in the output directory (``MAKEFUN_OUTPUT_DIR``,
default ``/output``), exactly as the bounty gate requires:
UTF-8 text, 1 to 1000 characters, not only whitespace.

Stdlib only. Fully deterministic: the recipe is a constant, so
every run writes byte-identical output.
"""

import argparse
import hashlib
import os
import sys

RECIPE = """One Pound Banana Cake
Heat oven to 170°C (340°F). Butter and line a large loaf tin.
Cream 1 lb butter (454 g) with 1 lb sugar (454 g) until pale and fluffy, about 4 minutes; this traps the air that lifts the cake. Beat in 1 lb eggs (454 g, about 8-9 large), one at a time. Fold in 1 lb flour (454 g) until just combined, then fold in 1 lb very ripe bananas (454 g peeled, black-spotted), mashed.
Bake 60-70 minutes until golden, a skewer comes out clean and the top springs back. Cool in the tin 10 minutes, then turn out. Slice into a moist, golden crumb smelling of caramelised banana. Serve warm with butter, or cold with tea.
Variations: fold in dark chocolate chips and chopped walnuts; or top with brown-butter cinnamon streusel before baking.
Tips: weigh bananas peeled - skins lie. Stop mixing the moment the flour disappears, or the cake will not rise evenly. Bake until the skewer is clean, then cool in the tin so the crumb sets moist and the banana flavour deepens."""

MAX_CHARS = 1000


def validate(recipe: str) -> None:
    """Enforce the kit gate on the recipe before anything is written."""
    if not 1 <= len(recipe) <= MAX_CHARS:
        raise ValueError(
            f"recipe is {len(recipe)} characters, gate needs 1-{MAX_CHARS}"
        )
    if not recipe.strip():
        raise ValueError("recipe is only whitespace")
    if any(line != line.rstrip() for line in recipe.split("\n")):
        raise ValueError("recipe has a line with trailing whitespace")
    if recipe.startswith("\n") or recipe.endswith("\n"):
        raise ValueError("recipe must not start or end with a blank line")
    if any(ord(ch) < 0x20 and ch not in "\n\t" for ch in recipe):
        raise ValueError("recipe contains a control character")
    data = recipe.encode("utf-8")  # raises if not valid UTF-8
    if len(data) > MAX_CHARS:
        raise ValueError(
            f"recipe is {len(data)} UTF-8 bytes, gate needs at most {MAX_CHARS}"
        )
    for needed in ("454 g", "170°C", "60-70 minutes", "Variations:", "Tips:"):
        if needed not in recipe:
            raise ValueError(f"recipe is missing required part: {needed}")
    for ingredient in ("butter", "sugar", "eggs", "flour", "bananas"):
        if f"1 lb {ingredient}" not in recipe and ingredient not in recipe:
            raise ValueError(f"recipe is missing ingredient: {ingredient}")


def write_recipe(out_dir: str) -> str:
    validate(RECIPE)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = RECIPE.encode("utf-8")
    with open(path, "wb") as f:
        f.write(data)
    with open(path, "rb") as f:
        on_disk = f.read()
    if on_disk != data:
        raise RuntimeError("read-back check failed: bytes on disk differ")
    # Prove the bytes on disk pass the gate as written, not just that
    # they match what we intended to write.
    validate(on_disk.decode("utf-8"))
    print(
        f"wrote {path} ({len(RECIPE)} characters, {len(data)} bytes, "
        f"sha256 {hashlib.sha256(data).hexdigest()})"
    )
    return path


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Write the banana cake recipe to entry.txt."
    )
    parser.add_argument(
        "--out-dir",
        default=None,
        help="output directory (default: $MAKEFUN_OUTPUT_DIR or /output)",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="validate the recipe without writing anything",
    )
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        # argparse exits 2 on a bad argument; normalise to exit 1 so
        # any bad invocation fails the same way.
        return 0 if exc.code == 0 else 1
    if args.verify_only:
        validate(RECIPE)
        print(f"recipe valid: {len(RECIPE)} characters, no output written")
        return 0
    out_dir = args.out_dir or os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    write_recipe(out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())

