# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens reviewed as images: qa/screenshots/desktop-home.png, qa/screenshots/tablet-text-200.png and qa/screenshots/phone-text-250.png (3 of 3 allowed).

## Direction

- Product: a study page for one learning-theory result and our repeat of its synthetic experiment.
- Character: exact, unhurried, chalky.
- World: a seminar blackboard (slate board in dark mode, paper handout in light mode).
- Moments: the 41-model paired-gap strip and the selected model's chalk tick pair.
- Signature: the chalk tick pair, grey tick for linear scores, blue tick for the piecewise linear class.

## Signs found and fixed

- Visuals: the gap chart's SVG scaled to the full 76rem column, so its 12px axis labels rendered near 19px and outweighed the body text. Fixed by capping the chart at 48rem.
- Copy: the "Saved results loaded" status line sat above the headline at body size, chrome competing with the title. It is now a small muted sans line. Hiding it visually was tried and reverted, because a 1px clipped box fails the QA narrow-text check at 200 and 250 percent text.
- Type: the command path in the export note hyphenated across lines at 200 percent text ("web-site"). Code spans no longer hyphenate.
- Copy: one negative-parallel sentence ("the scoring class, not the loss") rewritten as a direct statement.
- Spacing and type at 250 percent text on phone: the headline squeezed to a few words per line and overflowed by 13px in the first QA run. Fixed with a smaller headline size below 40rem; the rerun passes both enlarged-text checks.

## Signs checked and absent

No gradients, glows, blobs or glass cards. No emoji or icons. Headings at weight 500, sentence case, no uppercase tracked labels. One accent (blue chalk) used for the treatment arm, the selected model and the interval band. Two data colors only. No pills or badges. No motion beyond a press scale; nothing animates on load.

## Left as is

- The model list scrolls inside its own region (41 rows); a shorter list would hide real cases.
- Per-model numbers in the bench and chart come from the validated per-model results (results/extension/eval-1/results.json, projected and checked by build/check_projection.py), not from claims.json display values. Summary numbers in the page text all come from claims.json.
