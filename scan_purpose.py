"""The `purpose` filter shared by scan_stash_tabs and price_tab.

A stash scan is done for different reasons. `purpose` picks which scanned items
come back; both tools call keep() so the two can't drift apart. With no purpose
every tool behaves exactly as it did before.

  prices  items worth selling: rares over the bar, uniques at or above min_price
  build   gear a character could wear: rares and uniques with a known slot,
          needing at most character_level when that is given. This only
          shortlists; whether one is an upgrade is a job for PoB.
  vendor  what is left: rares under the bar, uniques priced below min_price.
          Uniques poe.ninja doesn't list are never put here, since their value
          is unknown.
"""

PURPOSES = ("prices", "build", "vendor")

PURPOSE_SCHEMA = {
    "type": "string",
    "enum": list(PURPOSES),
    "description": (
        "What the scan is for. prices: items worth selling. build: gear with a known slot, "
        "needing at most character_level when given. vendor: low score or low price. "
        "Omit to get the same result as before this option existed."
    ),
}

CHARACTER_LEVEL_SCHEMA = {
    "type": "integer",
    "description": "With purpose build: only items whose level requirement is at most this. Ignored otherwise.",
}


def parse_purpose(value) -> str | None:
    """Normalise a purpose argument. Empty means none; anything unknown raises ValueError."""
    if value is None or str(value).strip() == "":
        return None
    p = str(value).strip().lower()
    if p not in PURPOSES:
        raise ValueError(f"purpose must be one of {', '.join(PURPOSES)} (got {value!r})")
    return p


def keep(purpose: str | None, *, worth_selling: bool | None, slot: str,
         required_level: int, character_level: int | None = None) -> bool:
    """Whether an item belongs in the result for `purpose`.

    worth_selling: True or False when the tool could judge it, None when it
    couldn't (a unique poe.ninja doesn't list). slot: the rare_scorer category,
    "Unknown" when the base isn't wearable gear.
    """
    if purpose is None:
        return True
    if purpose == "prices":
        return worth_selling is True
    if purpose == "vendor":
        return worth_selling is False
    if purpose == "build":
        if not slot or slot == "Unknown":
            return False
        return character_level is None or (required_level or 0) <= character_level
    raise ValueError(f"unknown purpose {purpose!r}")
