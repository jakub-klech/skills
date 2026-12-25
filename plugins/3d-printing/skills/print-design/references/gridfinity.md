# Gridfinity

Read fit dimensions (clearances, magnet pockets) from `v_print3d_calibration_current` for the current context; here are only the geometry rules.

- Grid 42 mm, height unit 7 mm, no scaling.
- Bin: 41.5 mm per cell (clearance 0.25 per side).
- Foot: profile 0.8 / 1.8 / 2.15, height 4.75. Vertical corners with a radius of 3.75. A sharp corner is not Gridfinity.
- Below z 4.75 nothing goes beyond the envelope of the feet (gate check K14).
- Openwork or thin floor: the floor lies in the feet on the bed (cups). A floor above empty feet gives flat bridges and is an error (check K05).
- Stacking lip: the foot profile minus the clearance. Check stacking at the nominal height and at the height reduced by the clearance.
- Magnet pocket: the standard from the calibration register, only in the context in which it was measured.
- Split baseplates larger than the print volume into parts and join them with a dovetail in the margin.
- A coupon or cutout with a fragment of a foot: the cut edge must not fall where the full part has support from the neighboring foot.
