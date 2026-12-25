# A coupon cut from parts

A coupon checks unknowns (a fit in a new context, a new detail). Design errors (bridges, cantilevers, skins) are caught by the gate, not by a coupon.

## Construction

- The cutouts come from the real parts and from the same generator as the full part. Separate geometry "just to try" proves nothing.
- Every cutout is one island on the first layer. A groove open from the bed cuts the cutout into strips that break off.
- A cutout does not end where the full part has a support or a bridge. Check the cut edge in the gate (K05): a cantilever at the cut edge that the full part does not have is a defect of the coupon.
- You mark variants of one variable with dots (1, 2, 3). One variable per cutout.
- A coupon goes through the gate like a full part.
- A ready-made community test first. From a model site you take only the mesh: the author's project carries their settings.

## Coupon documents

In the coupon's `settings.md`:
- a table: part, dots, variant, what it checks (number of the unknown)
- a legend of the layout on the bed and the order of the review
- overhangs and bridges that stay on purpose, with a dimension

Review instructions for the user: steps in order, a drawing, a results template to copy.

## Review

- A trial in the hand decides about a fit, not calipers. "Holds without force", not "press fit".
- Try magnet pockets one at a time, with the other magnets away.
- Photos: an element with a visible variant mark, then its rotations, then the next one.
- You record the result according to the `print-review` skill (observations) and `print-calibration` (the fit with its context in the register).
- A table after the review: assumption, measured, decision. A change of a generator parameter after the user approves.
