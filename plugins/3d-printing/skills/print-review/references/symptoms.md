# Symptoms, causes, actions and photo protocol

A starter version from practice on one Bambu Lab printer. The table suggests the first hypothesis; the check in the "check" column decides.

## Symptom, cause, action

| symptom | most common cause | letter | check | action |
|---|---|---|---|---|
| loops and strings under the ceiling of a hole, a ring in the air | flat ceiling over a hole or counterbore from the bed | M | model section, layer preview, gate K06 | geometry change (sacrificial layers, a cone, another screw direction) |
| part detached, a narrow strip knocked over | first layer island too small | M | gate K02 | fix of the cutout or orientation |
| punctured skin, an imprint of lettering on the other side | too few layers above a pocket or behind lettering | M | gate K07, thickness in the section | more material above the pocket |
| a shape on the first layer flooded into a rectangle or gone | feature thinner than a layer | M | gate K03 | shape extruded to full layers |
| large flat surfaces hang, strings from below | floor or ceiling over a void | M | gate K05 (bridges, cantilevers) | floor in the feet, support in the model |
| hanging perimeters and a see-through gap in the first layer above a small void (crossing of feet, meeting corners) | a void wider than about 3 mm under a skin of 2 layers, a short span | M | gate K05 (void width), layer sections at the defect | a chimney or support in the model |
| defects growing with height on thin walls | vibration of the free end | M, then P | slow motion film, gate K10 | printing flat, tying the walls together, slowing down from a height |
| infill showing through, uneven gloss of the top | internal solid layers too fast | P | volumetric speed in the preview | a limit in the preset (value from the calibration register) |
| delaminated edges of steps, burrs in holes | raised overhang speeds | P | comparison with the system preset | system overhangs |
| diagonal scratches on a fresh layer, the nozzle digging into the 1st or 2nd layer | cause not settled; candidates: retraction in infill, first layer height, excess at crossings, Z axis | no letter until a test settles it | a photo of the layer, comparison of filaments on the same file | observation, a test of one variable after the user's decision |
| fluffy, hair-thin strings, darker against the part (PLA Matte) | oozing on travels without retraction | P | as above; common cause with the scratches | a travel test first, then temperature on a stringing test |
| PETG strings | Generic preset instead of the manufacturer's preset | P | name of the filament preset in the file | the right preset; only then temperature, retraction |
| blobs on corners, uneven lines on one wall | seam | P | seam view in the preview | seam test |
| round holes slightly too small | hole shrinkage in FDM, a constant trait | C | dimensional coupon | a fit in the model from the calibration register, not compensation in the slicer |
| outline and ovality out of tolerance | motion calibration (Vision Encoder) out of date or turned off | C, H | the switch in the print options, `valid_until` in the register | calibration |
| streaks, underextrusion with one spool | spool or feeding (cardboard, resistance) | F | the same file with another spool | another spool, external holder |
| message about too much resistance in the AMS | cardboard spool, rims | F, H | turning the spool by hand | adapter, rewinding, external holder |
| Z dimension different than in the model | thickness is not a multiple of the layer | M | gate K08 | dimension fix |
| magnet does not hold | wrong pocket type or plastic between the magnet and the steel | M, R | a trial of each pocket separately | pocket standard from the register; a question about what is on the other side |
| part agrees with the model but does not work (contents stick out, catch) | a requirement was not collected | R | comparison with the REQUIREMENTS document, gate K13 | a new R-xx, a new version of the model |
| joint cannot be assembled or collides while being inserted | collision on the assembly path | M | gate K12 | joint fix |
| rough surface, marks, texture | a feature of the model or plate | 0 | a question to the user, the author's model | none |

## Photo protocol

A list for the user at the first review of a given type of part:
- print summary screen (or a screenshot from Bambu Handy)
- the bottom (first layer) straight on
- walls in side light (lines, seam and vibration are visible only at an angle)
- the top surface in side light
- every overhang, bridge, hole and pocket up close
- a part with a fit: the assembly and a photo of the gap
- coupon: an element with a visible variant mark, then its rotations, then the next one
- for a defect: one photo with a ruler or calipers in the frame
- a new preset or filament: the first 2 to 3 layers during printing

## Lessons from reviews

- Dark streaks on matte white turned out to be thin strings, not dirt: describe an unknown mark and ask.
- An observation assigned to the wrong feature needed a correction: the user names the feature.
- Weighing the spool after a series of tests without grams is a check of the inventory bookkeeping; propose it at an approximate stock, not routinely.
