---
name: artifact-template-colloquium
description: "Create or revise an 안양대학교 HK3.0사업단 colloquium poster in the approved house format. Use when the user invokes $artifact-template-colloquium, names Colloquium 포스터, or asks for a 콜로키움 포스터 in their usual format."
---

# Colloquium 포스터

Create a publication-ready Korean colloquium poster using the approved 35th colloquium design. Treat the archive as a visual and technical reference and the current user's material as the source of event facts.

## Source files

- `artifact-template.json` identifies the canonical PNG and gallery preview. Keep both unchanged.
- `assets/layout/work/colloquium-poster.py` is the ReportLab source for the approved layout. Copy the layout directory to the task workspace before changing or executing the source. Copy it outside the public checkout; do not commit event-specific source or outputs. Its bundled preview supplies the reference artwork, and its `outputs` folder supplies the two approved organizer logos.
- `assets/approved-poster.pdf` is the typeset PDF reference.

## Layout

- Use an ivory ground, dark ink, restrained blue accents, thin rules, and generous side margins. Use the same Korean serif headline and sans-serif supporting typography. The approved Windows faces are HANBatang Bold and Malgun Gothic regular and bold.
- Put the Anyang HK3.0 logo and the edition label on the same small top line, with a short vertical separator. Give the research topic the strongest visual weight. Wrap it at a meaningful phrase boundary, normally onto two lines, and use 『 』 for book titles in Korean unless the user specifies otherwise.
- Place two supplied photographs in a compact cluster at upper right, with a modest overlap and soft contrast. Keep them clear of the headline text. The 35th colloquium's title page and inscription are event-specific examples. Reuse those images only when requested or when continuing work on that event. Do not add a large background edition number.
- Group the date, time, location and address in the shallow pale-blue band. Put the moderator at the right of the program heading.
- Align times in a narrow left column. Put each presentation title first, then the speaker and affiliation on a smaller supporting line. Preserve a clear distinction between main talk title and any subtitle. Use light rules between blocks and allow enough leading for wrapped lines. Put the discussion in its own schedule row when included.
- Use one compact row for organizers in the footer. When those organizations are credited, use the retained Anyang and SNU logos and the 시나브로공방 wordmark together in the same cobalt blue (`#394F9B`). Follow the current event's organizer list and use updated assets if supplied. Keep upper and lower margins visually balanced.
- For HK project events with these sponsors, add a separate 후원 row below the organizers and use the included official 교육부 and 한국연구재단 logos in their source colors. Follow the sponsor information confirmed for the current event.

## Production

1. Use the current event information for the edition, topic, time, venue, moderator, speakers, affiliations, presentation titles, discussion and organizers. Keep exact title wording and script. Base any slot calculations only on timings the user supplies or confirms. Keep example event information out of new posters.
2. Reuse the bundled ReportLab layout to typeset selectable, accurately spelled text, and use the supplied images and logos as source assets. For new artwork, replace the reference screenshot crop in the copied renderer with proportional placements of the supplied files at the same scale and position. Keep the background restrained. Adjust row spacing to the current program rather than cramming content into fixed slots. If the user changes the layout explicitly, follow that request.
3. Export a shareable PNG and a single-page PDF. The approved reference is 1080 × 1392 pixels at shared-image size. Render and visually inspect the full poster and a phone-width preview. Check text, names, schedule, book-title brackets, photo crop, and logo placement. Deliver the final PNG and PDF in the task output folder.


## Linux / Codex Cloud

At repository setup time run `bash scripts/setup-cloud.sh`; use the prepared `.venv/bin/python` or compatible Python. The renderer prefers the approved Windows fonts if present; otherwise it embeds Korean Noto CJK fonts (override the directory with `HK3_FONT_DIR`). The Linux typefaces will not match the Windows reference pixel-for-pixel. Check all line widths and glyphs, including uncommon Han and Greek characters, and reflow if necessary; do not silently change a title or substitute missing characters.

The bundled source is a 35th-event example, not a generic event generator. Copy the entire layout privately, replace all event facts and photo sources, and run the edited copy with `--output-dir /absolute/private/result-directory --png`. Rename the output files to the current event; the example source defaults to the 35th filenames. Never run it in the repo for a new event. Do not commit or open a PR for event inputs, edited template copies, or outputs. See the root README for mobile cloud usage.
