# Test catalog

An example catalog, change it to your own. Files and generators are in `prints\tests\` in the project folder; results in `print3d_calibration`, the course in `print3d_journal` (search by the test code). Do not read the state "done" or "to do" from here, only from the register and the dashboard.

| code | what it checks | variable | model | level |
|---|---|---|---|---|
| K (automatic) | flow dynamics | K | the printer's automatic routine | B |
| flow | flow rate | flow ratio | test from the Calibration menu: coarse pass, then fine | B |
| max flow | highest volumetric flow | MVS | test from the Calibration menu, a range around the preset value | B |
| T1b | infill showing through on the top surface | speed of internal solid layers | description in the journal (search `T1b`) | C |
| T3 | vibration of tall thin walls | slowing down from a height | ready-made community test | A, C |
| T4 | seam, blobs on corners | seam setting | ready-made community test | C |
| T5 | dimensions: holes, nut pockets, inserts, outline | dimension in the model | dimensional coupon (generator in `prints\tests\`) | D |
| T5c | hole compensation in the slicer | compensation | only as a separate test, not as a fix | D |
| T6d | stringing | preset, then temperature, then retraction | ready-made community test, mesh only | B |
| T7 | magnet pockets | shape and dimension of the pocket | pocket coupon (generator in `prints\tests\`) | D |
| T8 | travel scratches on a fresh layer | retraction in infill | a print with a large flat layer | C |
| VE | motion accuracy | Vision Encoder calibration | the printer's procedure, then T5 | A |

Rules:
- The result of T5 and T7 applies only in its context (the skill, section "Context and validity of a result").
- Record a rejected variant in the register too, with the reason, so that it does not come back.
- A new test gets the next T code only when no existing one checks that variable.
