# UI spec: one-vs-all logistic over two scoring classes

## Audience and job

A reader who knows multiclass classification and wants to know, in a few minutes, what Zhang and Agarwal (NeurIPS 2020) showed about surrogate losses and scoring classes, how close our reimplementation came, and how large the one-vs-all gap is on a typical random true model. The page's job: show the paper's Figure 1 result, then our 41-model measurement, then let the reader pick one real true model, read its evidence, compare it with another and export the record.

## Direction

- Product: a study page for one learning-theory result and our repeat of its synthetic experiment.
- Character: exact, unhurried, chalky.
- World: a seminar blackboard where the construction of Section 5.1 would be sketched. Slate surface, chalk text, one blue chalk.
- Moments: the 41-model paired-gap strip, and the chalk tick pair of the selected model.
- Signature: the chalk tick pair. Each true model is two ticks on one accuracy rule, the linear-score arm in grey chalk and the piecewise linear arm in blue chalk, joined by the gap stroke. It appears in the first-screen saved example and in the bench, nowhere else.

## Type pairing

Gill Sans (headings and labels, weight 400 and 500) with Charter (body text) and Menlo (seeds and figures, tabular). All system stacks, no web fonts. Sizes from one scale: 0.875, 1, 1.25, 1.563, 2.441 rem. Headings at 500, never above 600. Sentence case everywhere.

## Palette with contrast

Dark board is the default; a light paper handout follows `prefers-color-scheme: light`. Every pair and its measured ratio is in `palette.json` (lowest text pair 5.47 to 1, lowest line pair 3.51 to 1).

- Board `#26302c`, raised board `#2f3a35`, chalk text `#ece9e0`, secondary `#c3c8bf`, muted `#a9b3ab`.
- Paper `#f6f5f0`, raised paper `#ebeae3`, ink `#1f2723`, secondary `#46524b`, muted `#4f5a53`.
- Accent: blue chalk `#70bedb` (registry claimed). On paper it is used only as a fill behind ink text; blue text on paper uses `#1d6280`.
- Two data colors only: control arm grey chalk, treatment arm blue chalk. Hairlines are text color at 10 percent.

## Spacing

4px grid: 8, 12, 16, 24, 32, 48, 64. Card padding 24, gaps 24, section breaks 48. Body measure capped at 68ch.

## Layout archetype

Seminar blackboard split. First screen: question, the paper's Figure 1 result, our finding with its denominator and the control result on the left; one saved true model (seed 2000) drawn as a chalk tick pair on the right, with one action (open it in the bench). Below: the paper half and our half as two columns, each under a heading that names its setting. Then the model bench (list, evidence sheet, compare picker, export) and the one measured chart. Closed disclosures last: application, extension, reproduction, methods and limits, evidence, sources and licenses. Columns use `.stack-grid` and facts use `.pair-list`, so 200 and 250 percent text stacks to one column.

## Signature visualisation

The paired-gap strip: 41 models sorted by gap, one dot each, a dashed line at the 0.01 floor, a shaded band for the 95 percent bootstrap interval of the mean, and the selected model ringed. It is the only chart. The chalk tick pair is a glyph inside the evidence sheet, not a second chart.

## Control states

Buttons and list items: idle hairline border, hover a surface step (inside `hover:hover`), focus a 3px chalk outline, pressed `aria-pressed="true"` with the blue chalk fill and board text, disabled 50 percent opacity with `aria-disabled`. Loading uses `aria-busy` on the status line; a failed load shows an explained error with Retry. Storage is wrapped in try and catch; the bench remembers the last model and compare choice when storage works.

## Motion

None on load. No playback: the data has no time axis, so a step-through would be decoration. Hover is a color step only. Reduced motion changes nothing because nothing moves.

## Copy tone

Plain, specific, numbers with denominators, limits next to the claim they limit. No exclamation marks, no hype. The inconclusive verdict is stated as the protocol defined it.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0), signs list: decided quiet chrome, one accent, two weights, no uppercase tracked labels.
2. The paper's own Figure 1 layout (two panels, one per scoring class): decided the two-arm pairing and grey versus blue split.
3. Classroom blackboards: decided the slate and chalk palette and the dashed floor line drawn like a chalk guide.
4. Tufte style strip plots: decided one dot per model, sorted, no bars.
