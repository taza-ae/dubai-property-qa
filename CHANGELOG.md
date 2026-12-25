# Changes

## v1.0.2 (25 December 2026)

No question and no gold answer changed.

- Eight Golden Visa items (gv-01, gv-02, gv-07 to gv-10, gv-12, gv-13) named the Dubai Land Department's service page
  as their source. The department took that page off its site (seen on 25 December 2026); the items now link the
  Internet Archive's copy of 23 December 2026, which shows the same figures.

## v1.0.1 (24 December 2026)

- README: short FAQ, BibTeX and links to the rest of Taza's open data. No question changed.
- Results: the table now shows four models. One of the five in v1.0.0 was taken out, with its raw answers, and the
  averages in the README are worked out again over the eight runs that stay. No other score changed.
- lighteval: a new task file that runs with lighteval 0.13.0; the first one did not. The tasks are now named
  `dubai_property_qa:en` and `dubai_property_qa:ar`. The README names library versions it works with.
- Tests: the lighteval task gives the same verdict as the scorer on every published answer.

## v1.0.0 (14 December 2026)

First release.
- 116 questions, each in English and Arabic: Dubai Land Department fees on a sale, an off-plan sale and a mortgage;
  the Central Bank's loan-to-value caps (both versions) and other mortgage limits; home-loan fee caps; the
  rent-increase bands of Decree 43/2013; tenancy notice periods; Ejari fees; the Golden Visa property route.
- Every item cites rule records of dubai-property-rules v1.0.0 and their official sources, read on 13 December 2026.
- A standard-library runner and scorer, task files for lm-evaluation-harness and lighteval, and a Hugging Face dataset
  card.
- Results of December 2026 for five models, in English and Arabic, with every raw answer.

## Retired items

None yet. An item whose rule changes is retired here with its id and date, and never edited.
