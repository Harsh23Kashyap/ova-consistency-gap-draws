# Gap

## Demonstrated

Zhang and Agarwal (NeurIPS 2020) prove that minimizing a one-vs-all logistic or hinge surrogate over linear scores is not consistent with respect to the linear class even when labels come from a true linear multiclass model, and that the same surrogates over a shared piecewise linear class (n linear scores, then a min over pairwise differences) are. Empirically (Section 5.1), on one synthetic model with d = 2 and n = 4, one-vs-all logistic over linear scores reaches test accuracy 0.886 with 10,000 training points and the piecewise linear version reaches 0.986 (Figure 1). Figure 3 left shows the same split over a sample-size sweep. Assumptions: realizable labels, uniform inputs on a disk, one true model, one random initialization (footnote 7), no error bars.

## Reproducible here

No code is released, so the mechanism is reimplemented in PyTorch CPU from the paper text (src/core.py). The synthetic generator is stated in full except the random seed, so the construction can be regenerated but not the exact model of Figure 1. One training run at 10,000 points takes seconds to under a minute on this laptop CPU, so many true models fit inside the time box.

## Weakness

The empirical claim rests on a single random draw of the true model. With n = 4 classes in 2D, whether one-vs-all over linear scores fails depends on geometry: a class whose region touches two or more other classes inside the disk cannot be separated from the rest by one line, while a class with a single neighbour can. A favourable or unfavourable draw could make the 0.886 versus 0.986 split larger or smaller than typical. The non-convex objective over the piecewise linear class is reported for one initialization only.

## Prior work

The paper itself flags the single initialization and says results were "fairly stable" for most data sets (footnote 7) but does not report the spread. The failure of one-vs-all over linear scores is from Long and Servedio (ICML 2013), cited by the paper and not read here. No later work that repeats the Section 5.1 synthetic experiment over many true models was looked for (quick depth).

## Outcomes

- Useful: the mean paired gap (piecewise linear minus linear, one-vs-all logistic) over independently drawn true models is positive with a 95 percent interval excluding 0, so the Figure 1 split is typical and not a single-draw artefact.
- Tie: the interval sits inside plus or minus 0.01, so on a typical draw the two classes perform the same and the Figure 1 gap is a property of that draw.
- Failure of the reproduction: multiclass logistic does not reach 0.97 on the development models, which would mean our training settings do not match the paper's and the gap cannot be read.
