"""Singapore phone number recognizer.

Recognised forms:
- Mobile: 8 or 9 prefix + 7 more digits (e.g. 8123 4567, 9123 4567).
- Landline: 6 prefix + 7 more digits.
- Voip: 3 prefix + 7 more digits (introduced ~2010).
- With country code: optional +65, 65 or 0065 prefix, bare or in
  brackets, with an optional space or hyphen before the number.

The span is the number with its country code, including the brackets in
"(+65)". Spaces, line breaks, hyphens and brackets around the whole
number are left out, so replacing the span keeps the surrounding text.

Up to three whole numbers written with nothing between them, as in text
extracted from a table, each get their own span: "8000000180000002"
gives two. Any other eight digits inside a longer digit run
("180000001") may be part of an account number, or a phone number stuck
to other digits. The recognizer reports them at a low score, so the
consuming pipeline can keep or drop them with a score threshold.
PHONE_FORMAT_RE does not match them.

Generic-looking 8-digit sequences without the leading SG prefix
constraint are not matched. Presidio's built-in PHONE_NUMBER recogniser
is too permissive for the SG context (it flags 8-digit dates, unit
numbers, and ID numbers), which is why this custom one exists.

Same lazy-Presidio-import pattern as the other SG recognisers.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from presidio_analyzer import PatternRecognizer

SG_PHONE_ENTITY: str = "SG_PHONE"

# Country code: +65, 65 or 0065.
_CC: str = r"(?:\+?65|0065)"

# Local-number body: a single leading digit from {3, 6, 8, 9}, followed
# by 7 more digits, with optional single space or hyphen after the 4th
# digit (the conventional SG visual grouping like 9123 4567).
_LOCAL: str = r"[3689]\d{3}[\s\-]?\d{4}"

# Numbers written with nothing between them, up to three. A limit is
# needed because lookbehinds must have a fixed width, and because an
# unlimited lookahead could take exponential time on a long digit string.

# End of a number: no digit follows, or one or two whole numbers do.
_END: str = rf"(?=(?:(?:(?:65|0065)[\s\-]?)?{_LOCAL}){{0,2}}(?!\d))"

# Start of a number that begins with a digit: no digit precedes it, or
# one or two whole numbers do. Every way of writing those numbers gets
# its own lookbehind, since each has a different width.
_JOINED_FORMS: tuple[str, ...] = tuple(
    rf"{cc}[3689]\d{{3}}{sep}\d{{4}}" for cc in ("", "65", "0065") for sep in ("", r"[\s\-]")
)
_START: str = "(?:{})".format(
    "|".join(
        [r"(?<!\d)"] + [rf"(?<=(?<!\d){a}{b})" for a in _JOINED_FORMS for b in ("", *_JOINED_FORMS)]
    )
)

# The country code is optional, bare or in a complete pair of brackets,
# e.g. "+65 9123 4567" or "(+65) 9123 4567". The brackets and the
# separator after it sit inside the optional group, so they match only
# together with a country code: "(9123 4567)" gives "9123 4567".
# A match that begins with "+" or "(" needs no start check.
_PHONE_REGEX: str = (
    rf"(?:\({_CC}\)[\s\-]?|\+65[\s\-]?|{_START}(?:(?:65|0065)[\s\-]?)?){_LOCAL}{_END}"
)

# The same forms with no check on the digits around them.
_LOOSE_REGEX: str = rf"(?:\({_CC}\)[\s\-]?|{_CC}[\s\-]?)?{_LOCAL}"

_SCORE: float = 0.6
_LOOSE_SCORE: float = 0.3

_CONTEXT: tuple[str, ...] = (
    "phone",
    "mobile",
    "tel",
    "telephone",
    "contact",
    "call",
    "DID",
    "Singapore",
)


def build_recognizer() -> PatternRecognizer:
    """Return a Presidio PatternRecognizer for Singapore phone numbers."""
    from presidio_analyzer import Pattern, PatternRecognizer

    class _SGPhoneRecognizer(PatternRecognizer):
        def analyze(self, *args, **kwargs):
            # Presidio drops a result that lies inside a better one, but
            # keeps one that only partly overlaps it.
            results = super().analyze(*args, **kwargs)
            sure = [r for r in results if r.score >= _SCORE]
            return sure + [
                r
                for r in results
                if r.score < _SCORE and not any(r.start < s.end and s.start < r.end for s in sure)
            ]

    return _SGPhoneRecognizer(
        supported_entity=SG_PHONE_ENTITY,
        patterns=[
            Pattern(
                name="SG phone (3/6/8/9 prefix, optional +65)",
                regex=_PHONE_REGEX,
                # Lower than NRIC/FIN because there is no checksum to
                # confirm. Downstream pipelines (such as an LLM-as-judge
                # layer) can disambiguate ambiguous 8-digit-shaped
                # strings in context.
                score=_SCORE,
            ),
            Pattern(
                name="SG phone inside a longer digit run",
                regex=_LOOSE_REGEX,
                score=_LOOSE_SCORE,
            ),
        ],
        context=list(_CONTEXT),
        supported_language="en",
    )


PHONE_FORMAT_RE: re.Pattern[str] = re.compile(_PHONE_REGEX)
