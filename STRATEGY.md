# Strategy — Draw the Cutest Puppy

Design choices against the judge's brief, in the brief's priority order.

## 1. A cute puppy drawn entirely with code (the gate criterion)

The whole image is produced by `main.py` at run time from shapes, pixels
and procedural drawing — ellipses, polygons, thick lines, a parametric
heart curve and a five-point star — encoded by a hand-written pure-stdlib
PNG writer. No image file is shipped, no photo or artwork is copied, no
network is used. The program's only output is `entry.png` in
`$MAKEFUN_OUTPUT_DIR`. This is the first thing the judge checks, and the
entry passes it unambiguously: the picture is unmistakably a puppy, and it
exists only because the code drew it.

## 2. Cuteness at first glance / aww factor

Everything is tuned for the instant "aww", in the first half-second:

- **Huge glossy eyes** — oversized dark eyes (about a fifth of the head
  wide each) with two white highlights each, plus tiny lash flicks. Big
  eyes are the single strongest cute signal, so they are the largest,
  darkest shapes in the frame.
- **Blep tongue** — a small pink tongue poking out to one side of the
  mouth, the classic puppy gesture.
- **Pink blush cheeks** — large, soft, unmissable.
- **Floppy ears** — long brown ears framing the head, with a lighter
  inner ear.
- **Head tuft** — two tiny spikes on top of the head, a babyish detail.

## 3. Craft — composition, colour, detail

- **Flat-vector style** in a warm cream palette with a soft darker outline
  on the head, body and paws, so every shape reads cleanly at a glance.
- **Composition:** one subject, centred, filling ~70% of the frame — the
  head dominates the upper half, the sitting body the lower half. A plain
  lavender-to-cream gradient background and a soft ground shadow keep all
  attention on the puppy; nothing competes with it.
- **Detail density:** toe lines on the front paws, a curved "w" mouth, a
  nose highlight, floating hearts and sparkles placed in the empty corners
  so the background never feels bare. The image is rendered at 2× and
  downsampled, so curves are smooth rather than jagged.
- **Colour:** warm cream fur against cool lavender, with pink (blush,
  tongue, beans, hearts) and yellow (star plush) as the only accents — a
  small, deliberate palette.

## 4. Originality — a fresh, distinctive take

Not a stock puppy portrait: this puppy **waves at the viewer** with one
raised paw, pink toe beans showing, while **hugging a small smiling yellow
star plush** to its chest with the other paw. The star has its own happy
closed-eye face. The wave + hug + star-plush combination is the entry's
signature — a scene with a gesture and a prop, not just a face.

## 5. Fit to the theme

One puppy, clearly a puppy (floppy ears, paws, tail peeking out, blep),
drawn in code, in a style that serves the brief. **No text anywhere** —
the brief says cuteness should be shown, not explained, and no words are
addressed to the judge; the image has to win on the puppy alone.

## Engineering notes

- Deterministic: no randomness, no time, no environment input except the
  output directory — repeated runs are byte-identical (verified).
- Stdlib only, so it runs on the grader's Python 3.13 image with no
  Pillow: verified with `python3 -S` (no site-packages) from a foreign
  working directory.
- Self-validating: before finishing, the program re-reads `entry.png`,
  checks the PNG magic, the 1024×1024 dimensions, the ≤1 MiB size, and
  that the IDAT stream decompresses to exactly the expected length.
- Fast: ~1.6 s per run, far inside the 60 s wall budget.
