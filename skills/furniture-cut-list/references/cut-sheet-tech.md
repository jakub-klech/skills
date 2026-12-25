# Sheet for the carpenter: technique

- A new revision = a new generator (`gen_panelsN.py`) that takes helpers and CSS from the previous one (a slice of the source through `exec`) and geometry from `geoN.json`. Publish the same HTML file under the same artifact URL: after a break in the conversation (a new file path), publish with the `url` parameter of the existing artifact, otherwise you create a duplicate. Save the sheet URLs in the project files.
- Generate assembly texts that contain numbers (heights, distances from corners, clearances) with f-strings from the geometry; after changing a dimension, grep the HTML for the old values.
- Helpers `hdim()` and `vdim()` with extension lines and ticks; decimal separator as used in the workshop's country. Dimension font min. 13 px in drawing units, edge labels on separate lines (the left and right label must not overlap). Compute dimension labels from the geometry, do not type them by hand (they were once wrong on a mirrored drawing).
- CSS with color tokens and dark mode for the artifact, plus `@media print`: white background, `svg{max-height:118mm}`, `h2{break-after:avoid}`, page breaks before large drawings, tables with `break-inside:avoid`.
- After generating, take a screenshot of the whole page and a preview of the PDF pages (pdftoppm) and look at them: overlapping labels, cut-off tables, orphaned headings. Fix before sending.
- Send the PDF as a file (for printing), the page as an artifact. Remind the user that the artifact is private and has to be shared with the person who is meant to see it.
