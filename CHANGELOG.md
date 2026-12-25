# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.4.0] - 2026-12-25

### Added

- `SG_POSTAL` now matches "Singapore123456", with no space before the
  digits.
- `SG_POSTAL` now matches a postal code split 3 + 3 by one space, one
  no-break space or one line break, directly after "Singapore" or a
  standalone "S": "Singapore 123 456", "S 123 456", "S(123 456)". A
  comma, a line break, or both may come before the digits. After
  "Singapore" the span is the digits only; with an "S" it includes the
  prefix and brackets. "123 456" anywhere else still does not match, nor
  does "Singapore 123 456 789". Existing matches keep their spans, and
  every match keeps the 0.3 score.
- Known limits of the split form: an amount directly after the prefix
  matches ("Singapore 123 456 people"), and digits ending in "000" are
  refused, so that "Singapore 100 000 people" does not match.

## [0.3.0] - 2026-12-25

### Changed

- `SG_PHONE` spans now cover only the number and its country code. A
  space, line break, hyphen or opening bracket before a number with no
  country code used to be part of the span (" 8000 0001", "(8000 0001"),
  as did an opening bracket before the country code in
  "(+65 8000 0001)", so a consumer that replaced the span lost that
  character, and one that keyed on the span text saw one number as
  several values. Spans for those forms are now narrower.
- `SG_PHONE` now includes a bracketed country code followed by a space or
  hyphen: "(+65) 8000 0001" is one span, where it used to give
  " 8000 0001" and leave "(+65)" behind. Spans for that form are now
  wider. A consumer that compared span text will see different values for
  all of these forms.
- `SG_PHONE` now scores eight digits inside a longer digit run 0.3
  instead of 0.6: "180000001" still gives "80000001", but a consumer can
  drop it with a score threshold. Such a match may be part of an account
  number, or a phone number with an extra digit or stuck to other text. A
  consumer with a threshold above 0.3 stops seeing these matches unless
  Presidio's context boost raises them. Up to three whole numbers run
  together keep the 0.6 score, one span each: "8000000180000002" gives
  "80000001" and "80000002".
- `PHONE_FORMAT_RE`, which has no scores, no longer matches eight digits
  inside a longer digit run.

## [0.2.0] - 2026-10-18

### Changed

- `SG_POSTAL` now matches a postal code with a standalone "S" prefix
  ("S123456", "s123456", "S 123456", "S(123456)") and includes the prefix
  in the span. The unspaced form was missed entirely, since there is no
  word boundary between the "S" and the digits, and the spaced and
  bracketed forms left the "S" outside the span. Spans for those forms
  are now wider, so a consumer that compared span text sees "S 123456"
  where it used to see "123456". The prefix never joins a longer code
  ("S1234567", "S123456D"); bare six-digit matches are unchanged.

## [0.1.2] - 2026-08-18

### Changed

- Cross-validation fixtures now use repeated digits (`S1111111D` and
  friends) instead of random-looking ones. The previous set was generated
  rather than harvested, but a checksum-valid identifier is checksum-valid
  whoever holds it, and nothing in the number records where it came from,
  so a reader could not tell them apart from identifiers issued to real
  people. All fifteen were re-confirmed against samliew's validator, in a
  run that included two controls with known answers.
- The contributing rule now asks for a visibly fabricated shape, a repeated
  digit, a run, or zero-padded, rather than for values that "are not real".
  A short section explains why the shape matters more than the origin, and
  records that this project did not always meet its own rule.
- Attribution updated for Presidio's move out of Microsoft: the project
  now lives at `data-privacy-stack/presidio` and its LICENSE names the
  Presidio Contributors as copyright holder. `ATTRIBUTIONS.md`, `NOTICE`,
  the README, the package description, and the module docstring no
  longer credit Microsoft Corporation; an origin note records the
  history.
- Checksum provenance comments now name samliew's NRIC validator
  explicitly and point to the pinned `SAMLIEW_VALIDATED_SAMPLES`
  fixtures.

## [0.1.1] - 2026-05-23

Internal release. No package behaviour changes.

### Changed

- Publish workflow bumped to Node 24-compatible action majors:
  `actions/setup-python` v5 -> v6, `actions/upload-artifact` v4 -> v7,
  `actions/download-artifact` v4 -> v8. GitHub Actions runners
  default to Node 24 from 2026-06-02, after which the older
  versions emit deprecation warnings.

## [0.1.0] - 2026-05-23

Initial release. Extracted from the [pdpa-scrub](https://github.com/pdpa-tools/pdpa-scrub) project.

### Added

- `SG_NRIC` recognizer with full checksum validation (S and T series).
- `SG_FIN` recognizer with full checksum validation (F, G, and M series).
- `SG_PHONE` recognizer for Singapore phone numbers (3/6/8/9 prefix, optional +65 / 0065 country code).
- `SG_POSTAL` recognizer for 6-digit Singapore postal codes with address-context boosting.
- `INTERNAL_CODE` recognizer for configurable letter+digit code patterns (default: 3 letters + 4 digits).
- Top-level `all_recognizers()` convenience that returns the full bundle.
- Per-recognizer `*_FORMAT_RE` re-exports for callers that want the bare regex without Presidio.
- Test suite: 145+ tests including hand-verified fixtures, Hypothesis property-based round trips, samliew-cross-validated samples, format-regex behaviour, and Presidio integration.

[Unreleased]: https://github.com/pdpa-tools/presidio-sg-recognizers/compare/v0.4.0...HEAD
[0.4.0]: https://github.com/pdpa-tools/presidio-sg-recognizers/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/pdpa-tools/presidio-sg-recognizers/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/pdpa-tools/presidio-sg-recognizers/compare/v0.1.2...v0.2.0
[0.1.2]: https://github.com/pdpa-tools/presidio-sg-recognizers/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/pdpa-tools/presidio-sg-recognizers/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/pdpa-tools/presidio-sg-recognizers/releases/tag/v0.1.0
