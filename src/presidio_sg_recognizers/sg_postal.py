"""Singapore postal code recognizer.

Singapore postal codes are exactly 6 digits, often written with an "S"
prefix ("S123456", "S(123456)"). Some documents split the digits 3 + 3
with a space or a line break ("Singapore 123 456"). That form is matched
only directly after "Singapore" or a standalone S prefix, since
"123 456" alone is usually an amount.

Known limit: an amount in that position is matched too, as in
"Singapore 123 456 people". Split digits ending in "000" are refused,
which covers round amounts ("Singapore 100 000 people") and also misses
a postal code ending in "000" when it is split.
A bare 6-digit number is too ambiguous to flag on its own (phone
last-six, reference numbers, year-month concatenations), so this
recogniser relies on Presidio's context-boosting mechanism: the score is
set low at the regex layer, and address-shaped context words nearby
(e.g. "Singapore", "Blk", street suffixes) elevate it into the
detection range.

When context is absent the recogniser still produces a candidate; it is
the consuming pipeline's responsibility to set an appropriate score
threshold. Downstream layers (such as an LLM-as-judge) can pick up
genuinely-ambiguous cases.

Same lazy-Presidio-import pattern as the other SG recognisers.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from presidio_analyzer import PatternRecognizer

SG_POSTAL_ENTITY: str = "SG_POSTAL"

# Six digits in a row. Word boundaries on both sides prevent matches
# inside longer numeric runs (NRIC digits, account numbers, dates as
# YYYYMMDD). A standalone S prefix is part of the match ("S123456",
# "S 123456", "S(123456)"), so the unspaced form, which has no word
# boundary before its digits, is found too, and redacting the span
# leaves no stray "S". The prefix never joins a longer code
# ("S1234567", "S123456D").
_WHOLE: str = r"\b(?:[Ss][ \t]?\([ \t]?\d{6}[ \t]?\)|[Ss][ \t]?\d{6}\b|\d{6}\b)"

_SPACE: str = r"[ \t\u00a0]"

# Digits split 3 + 3 by one space, one no-break space, or one line break
# with any spaces around it. Not a comma: "123,456" is an amount. Refused
# when the last three are "000", or when more digits follow on the line
# ("123 456 789", "123 456,789"). Digits on the next line are allowed,
# since a phone number often follows an address there.
_SPLIT: str = (
    rf"\d{{3}}(?:[ \u00a0]|{_SPACE}*\r?\n{_SPACE}*)(?!000)\d{{3}}\b(?!(?:{_SPACE}*|[,.\-])\d)"
)

# What may stand between the prefix and the digits: spaces, and at most
# one comma, opening bracket or line break, or a comma and then a line
# break. The spaces are limited so that the lookbehinds below can cover
# every width.
_MAX_SPACES: int = 4
_SPACES: str = rf"{_SPACE}{{0,{_MAX_SPACES}}}"
_LINE_BREAK: str = rf"(?:,{_SPACES})?\r?\n"
_SEP: str = rf"{_SPACES}(?:,|\(|{_LINE_BREAK})?{_SPACES}"
_SEP_NO_BRACKET: str = rf"{_SPACES}(?:,|{_LINE_BREAK})?{_SPACES}"
# Three groups of spaces, a comma, and a two-character line break.
_SEP_MAX_WIDTH: int = 3 * _MAX_SPACES + 3

# "Singapore" and a separator stand before the digits, outside the match.
# Presidio compiles this with the `regex` package and POSTAL_FORMAT_RE
# with the standard `re`, which only allows fixed-width lookbehinds. So
# there is one lookbehind per separator width, and a lookahead inside it
# checks the separator's form. Both engines accept that.
_AFTER_SINGAPORE: str = "(?:{})".format(
    "|".join(
        rf"(?<=\b(?i:Singapore)(?={_SEP}\d)[\s,(]{{{width}}})"
        for width in range(_SEP_MAX_WIDTH + 1)
    )
)

# With an S prefix, the prefix and its brackets are part of the match. The
# "s" of a possessive ("Singapore's 123 456 residents") is not a prefix.
_S_SPLIT: str = (
    r"(?<!['\u2019])\b[Ss]"
    rf"(?:{_SPACE}?\({_SPACE}?{_SPLIT}(?:{_SPACE}?\))?|{_SEP_NO_BRACKET}{_SPLIT})"
)

_POSTAL_REGEX: str = rf"{_WHOLE}|{_S_SPLIT}|(?=\d){_AFTER_SINGAPORE}(?:\d{{6}}\b|{_SPLIT})"

# Context terms that elevate a bare 6-digit string to a likely postal
# code. Presidio's analyzer engine boosts the recogniser score when any
# of these appear within the proximity window.
_CONTEXT: tuple[str, ...] = (
    "Singapore",
    "postal",
    "postcode",
    "post code",
    "zip",
    "address",
    "Blk",
    "Block",
    "Road",
    "Street",
    "Avenue",
    "Lane",
    "Drive",
    "Crescent",
    "Boulevard",
    "Walk",
    "Way",
    "Circle",
    "Place",
    "Park",
)


def build_recognizer() -> PatternRecognizer:
    """Return a Presidio PatternRecognizer for Singapore postal codes."""
    from presidio_analyzer import Pattern, PatternRecognizer

    return PatternRecognizer(
        supported_entity=SG_POSTAL_ENTITY,
        patterns=[
            Pattern(
                name="SG postal code (6 digits with context)",
                regex=_POSTAL_REGEX,
                # Low base score; Presidio's context-boost mechanism
                # raises this when address-shaped surroundings are
                # present. Bare 6-digit numbers default to dropped.
                score=0.3,
            ),
        ],
        context=list(_CONTEXT),
        supported_language="en",
    )


POSTAL_FORMAT_RE: re.Pattern[str] = re.compile(_POSTAL_REGEX)
