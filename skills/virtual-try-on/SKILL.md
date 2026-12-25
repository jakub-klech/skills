---
name: virtual-try-on
description: "Virtual clothing try-on (VTON through fal.ai) on a photo of a person, from a product link or a garment photo: model choice, photo preparation, parameters, judging the result."
metadata:
  version: 2.0.0
---

# Virtual try-on (VTON, fal.ai)

Use this when the user gives a product link or a garment photo and wants to see how it looks on them or on another person. Tools: the Fal.ai connector (upload_file, run_model / submit_jobs, wait_for_jobs, show_media). Generation is paid: check the prices of both models with `get_pricing` or `estimate_cost` before the first use in a session and state them in your answer. Before a series of more than 5 images (both models together), give a cost estimate and wait for consent.

## Base photo (model_image)
- A photo of an adult who agreed to it, one fixed photo per person: background removed, white balance corrected, front view, arms along the body. Keep it in the fal library and use it as the default base. The photo goes to fal.ai servers: say so before the first upload.
- New base photos: straight front view, neutral light, arms along the body (crossed arms make testing tops difficult), no phone near the face. A mirror selfie distorts the face and hand.
- Phone photos may be rotated by an EXIF flag, and fal reads raw pixels: straighten them before uploading (PIL `ImageOps.exif_transpose`) and upload the straightened version.

## Garment photo (garment_image)
- Links to shop pages (H&M, Reserved, Zalando) are not accepted. Extract the direct URL of the product image (og:image or the gallery), in a browser if needed.
- Always look at the downloaded photo (Read) before VTON. og:image and file names can mislead (a file named "white" for a burgundy product), so do not trust the name for the color variant.
- Google VTON needs a packshot of the garment alone (flat lay), not a photo of a model in a full outfit.

## Model choice
| Goal | Model | Notes |
|---|---|---|
| Color and pattern of a single garment | `google/virtual-try-on` | Most faithful color and fabric. No category parameter: it takes the whole outfit from the product photo (a trousers packshot with a model in a white T-shirt also replaced the top and shoes). It changes body proportions (it shortened the legs), so do not judge proportions from it |
| Cut, proportions, top and bottom set | `fal-ai/fashn/tryon/v1.6` | `category` = `tops` / `bottoms`, `mode` = `quality`; keeps the rest of the outfit and the build. It flattens muted colors and small patterns (a burgundy micro-pattern came out gray-beige), sometimes shows moire on fabric, and once gave a short sleeve instead of a long one |

Default: Google for color, FASHN for cut and sets. When in doubt, run both and compare. For a set, run FASHN in two steps (top, then bottom on the result) and make the final color call for a single piece in Google.

## FASHN parameters
- Bottoms or a textured, complex base (cargo, patches): `segmentation_free=false`. With the default `true`, FASHN does not separate the area and leaves the original trousers.

## Judging the result
- VTON shows color, cut and style, not size fit. Judge size from the person's measurements and the brand's size chart.
- Color in shade or warm light comes out darker than the packshot. Always verify color against the product photo, and against the person's color palette if they know it.
- Give the verdict as for a purchase: YES / NO / MAYBE plus reasons, and if the user keeps a list of their clothes, check whether they already own something similar.
- Show the images (show_media) and say which model showed what and which to trust.
