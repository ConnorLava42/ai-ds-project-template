# Decisions

> Short log of choices that aren't obvious from the code, so future sessions (and you, in an
> interview) know *why*. Newest first. Add one when you pick between two reasonable options.

<!--
## YYYY-MM-DD - Use rolling-origin CV instead of a single holdout
**Context:** only 3 years of data; a single test year is noisy.
**Decision:** 4 expanding-window folds, test on each following quarter.
**Consequence:** training takes 4x longer; results reported as mean +/- sd.
-->
