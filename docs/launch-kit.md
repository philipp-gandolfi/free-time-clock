# Project introduction and feedback kit

Prepared December 11, 2026. The texts below are reusable drafts. A revised German
version was published on LinkedIn on December 12, 2026:
https://www.linkedin.com/feed/update/urn:li:activity:7537456022224011264/
The English draft has not been published.

## LinkedIn draft (German)

Bei Demurrage und Detention entscheidet schon die Wahl der Ereignisdaten darüber,
welchen Zeitraum wir überhaupt prüfen.

Verfügbarkeit bis Abholung? Abholung bis Leerrückgabe? Kalendertage oder
Montag bis Freitag? Zählt der Abschlusstag mit?

Aus meiner Arbeit in der internationalen Spedition entwickle ich free-time-clock:
ein offenes Python-Werkzeug für nachvollziehbare Prüfungen von D&D-Rechnungsdaten.
Ein kleiner Browser-Rechner macht die Datumszählung unter selbst vorgegebenen
Bedingungen sichtbar.

Ein synthetisches Beispiel: Beginn 1. November, Ende 6. November 2026,
vier freie Kalendertage ab Beginn, Abschlusstag eingeschlossen.
Das Modell zählt den 1.–4. November als frei und den 5.–6. November als
modellierte Gebührentage. Ob diese Bedingungen passen, bestimmt der jeweilige
Tarif oder Vertrag.

Der Stand ist Alpha. Alle veröffentlichten Beispiele sind synthetisch;
Produktionsgenauigkeit und Einsparungen im Betrieb sind bisher nicht gemessen.

Ausprobieren, ohne Installation:
https://philipp-gandolfi.github.io/free-time-clock/

Code und Anleitung:
https://github.com/philipp-gandolfi/free-time-clock

Welche Ereignisgrenze oder Freistellungsregel würdet ihr als Erstes testen?
Für öffentliche Rückmeldungen bitte ausschließlich synthetische Daten verwenden.

#Seefracht #Demurrage #Detention #OpenSource

## Short project introduction (English)

I work in international freight forwarding and am building free-time-clock,
an open-source Python tool for reviewing demurrage and detention invoice evidence.
Its browser calculator shows the dates counted under a supplied free-time policy.

Try the SYNTHETIC example: November 1–6, 2026, four free calendar days from
the opening date, closing day included. The model returns November 1–4 as free
and November 5–6 as modeled charge dates. Your tariff or agreement determines
the applicable settings.

Alpha software; all published examples are SYNTHETIC. Production accuracy and
savings have not been measured. Which event boundary or policy edge case would
you test first?

Demo: https://philipp-gandolfi.github.io/free-time-clock/
Source: https://github.com/philipp-gandolfi/free-time-clock

## Demonstration script (45–60 seconds)

1. Open the calculator with its prefilled SYNTHETIC inputs. State that it counts
   dates under supplied terms; it does not establish the applicable tariff.
2. Point to November 1 and November 6, four free days, calendar basis, counting
   from the opening date and closing day included.
3. Show four free dates and two modeled charge dates: November 5 and 6.
4. Exclude the closing day and calculate again. Show that only November 5 remains
   chargeable in this model. Restore the default before ending.
5. Show the event-pair guide and the source link. Invite one specific boundary
   example, using synthetic data only.

## A small task for a future collaborator

Reproduce a SYNTHETIC export-detention boundary case with the owner, using the
contract and current policy vectors as the reference. Agree the expected dates
first, add a missing case if one is found, and update its explanation together.
Use CONTRIBUTING.md for checks and the owner review. Record Co-authored-by only
for actual joint authorship, using the collaborator's verified GitHub email.
No collaborator is attributed by this document.

## Evidence behind the wording

| Statement | Source and verification rule | Evidence status |
|---|---|---|
| Four free dates and two modeled charge dates in the default example | `tests/fixtures/policy-vectors.json`, first case; run `node --test tests/js/calc.test.cjs` and compare exact date arrays | SYNTHETIC test result; not production evidence |
| Excluding November 6 leaves November 5 chargeable under the same settings | `tests/fixtures/policy-vectors.json`, second case; the Python and JavaScript suites compare the exact free and charge-date arrays | SYNTHETIC test result; not production evidence |
| Import/export event pairs | README, data-contract event table; compare all four pairs with the calculator guide | Documented model conventions; verify applicability against the actual agreement |
| Python invoice checks and evidence spans | README rule table `DD-001`–`DD-024` and `examples/reports/review.md` | Repository documentation and SYNTHETIC examples |
| Alpha and no measured production accuracy or savings | README status and Honest limits | Stated project limitation |

## Feedback measurement

Owner: Philipp Gandolfi. Baseline on December 11, 2026: **0 repository stars**,
read from GitHub's repository API before these changes. A star is an interest
signal, not proof of operational benefit.

At the end of the work session, record the PR URL, check results, merge state,
observed achievement state and final star count. If an achievement cannot be
observed, mark it unverified rather than inferred from a merge.

Review feedback on December 14, 2026. Compare the star count with the baseline,
but prioritize reproducible reports, useful policy cases and completed first
runs. Log the publication time and channel if a draft is published. Without
traffic attribution, do not claim that a particular post caused new stars.

Use existing channels and no paid promotion for this introduction. Record actual
owner/collaborator time and any metered tooling charges before judging its cost;
no hourly rate or full cost has been assumed. Continue based on useful feedback,
not the badge alone. This is a project introduction, not an operational pilot.

## Closing-day acceptance case

On December 12, 2026, Philipp Gandolfi selected the following acceptance case:
November 1–6, 2026, four free calendar days from the opening date, closing day
excluded; only November 5 is a modeled charge date. Codex implemented the shared
reference vector so both Python and JavaScript check that exact result.
The free dates remain November 1–4. This records a human-specified expectation
and AI implementation; it does not claim a second human contributor or guarantee
any GitHub achievement.
