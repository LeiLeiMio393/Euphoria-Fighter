# Raster edition: production and QA

## Scope and provenance

The starting point was the 0.2 viewer in `EuFi.zip` at [the hosting repository](https://github.com/LeiLeiMio393/Euphoria-Fighter/tree/6e17b5374dd7d5fa6fa12e2736499febbc5feed1). Its blob ID is `0521eb9405d89a435107948aa7cff76d2950352a`. That archive supplied the Python viewer, catalog, tests, measurements and earlier drawing sources, but no runtime PNGs, release images or Git directory. This edition continues that viewer and replaces its art. The old pen programs, SVGs, obsolete font notices and stale rectangles are not production inputs. No gameplay has been added.

## Reference checks

The [studio library](https://github.com/Miomio989/current-project) was examined outside the deliverable. None of the images, sheets or archive passwords are bundled. The raster requirement for this session supersedes the older source-medium guidance.

- Jin: G, `char1/A`, `char1/B`, the ponytail studies and the rail scenes. A chestnut sweep and red glass bead above a guarded palm; the near sleeve breaks white against the dark waistcoat. Broad red knife pleats, two light stocking bands and planted high tops. Watch the red knot lag the forward check.
- Seol-a: A and the three `char2` studies. A narrow garnet gaze, short pearl bob and dark dress with white jabot, bell cuffs and asymmetric tiers. Large **grey** wings with a darker second flight, not a luminous effect. The rising primaries separate before the shorter vanes settle. The crescent passes above her head.
- Na-rae: I, `char4/A` and the twin fan street mockup. Long ink hair, straight fringe, two **silver wing** pins and **acid green** linings. The leading leaves stack while the rear leaves open. The separated blade tips, narrowing silk and moving reflection are pixels of that drawing.
- The anatomy and face studies guided near/far eye widths, jaw, balance and proportions. The three final-sprite examples were evaluated as rhythm, edge and material references, not traced or pasted. The two design collections and earlier projects guided the layered metallic trim, faceted settings and palette contrast.
- The street, eclipse and train mockups informed a low horizon and dark rail structure in the first set. The armillary and vaulted gallery studies informed the column spacing, cool shafts and warm inlaid marble of the second. Portrait placement leaves room for the full wing and raised blade. Neither UI has a health bar or timer for nonexistent mechanics.

## Source of truth

Each numbered RGBA PNG in `drawings/<fighter>/` is an independently editable **whole drawing**, including hair, hands, weapon, garments and feet. The canvas is 348 x 282. Keep the horizontal anchor at the pixel edge x=176 and lowest contact row at y=272. Alpha is either 0 or 255. The adjacent `timing.json` holds positive integer durations in 60 Hz simulation ticks. Edit these files first; change the ink recipes too if a revision should replay from raw brushwork.

The included offline `studio/ink` programs record the original scanline brushwork. Each exposure has authored values for the weight change, material follow-through and action accents. The programs share palette and pixel-run instructions across cels. This is **script-assisted raster painting**, not 95 unrelated hand-painted canvases. A brush writes color indices directly onto one bitmap, then trims stray paint, fills pinholes and adds a selective cool rim. There is no path renderer, articulated model, rotating cutout, limb image, separate weapon image or runtime pose generation. The poses are not rendered from the previous release's drawings. The jacket is a separate raster painting at illustration scale.

`studio/pack.py` crops transparent margins only, checks contact and frame uniqueness, and packs a sheet plus `[x,y,width,height]`, pivot and exposure data in `art/cast/<fighter>/`. Pygame loads the page once, caches whole-cel mirrors and short reflections, and blits by exposure. A fixed integer clock selects the drawings. The right side starts 39 ticks out of phase; half speed preserves fractional ticks. Frame stepping advances to the nearest visible change on either side.

Stage plates have 64 pixels of horizontal overscan on each side. Floor lighting uses offline samples of the painted architecture; only the near shoe reflection follows the character. Parallax and atmosphere move, but the train and armillary belong to the painting. The bottom strip, weapon text and nameplates use an original bitmap alphabet. The player does not import any studio program or read `drawings/`.

## Rebuild and review

Use a separate environment for the optional studio tools. Offline exports were tested on CPython 3.11.2. From the project root:

```sh
python -m pip install -r studio/requirements.txt
python studio/pack.py --check
python studio/ink/saber.py
python studio/ink/lunar.py
python studio/ink/malachite.py
```

Ink replays and contact sheets go into ignored `proofs/`, never over the editable masters. Compare with `drawings/` before promoting edits. Use the following commands as needed to **replace** the corresponding outputs in `art/` and `print/`:

```sh
python studio/pack.py
python studio/trim.py
python studio/plates.py
python studio/crossing.py
python studio/solstice.py
python studio/cover.py
```

The trim program samples portraits from cel zero. It regenerates `hints.json` alongside the matching visual targets. The stage programs also accept `--preview filename.png` to save an uncropped full-width composition. The separate review program uses just the normal runtime dependencies:

```sh
python -m unittest -v
python studio/review.py
python measure.py --frames 3600
```

Review renders every exposure on both sides and locations at normal and half cadences without wall-clock pacing, then checks exposure coverage. It also captures the two README images from the display surface. To judge timing interactively use T in the normal viewer and compare the same motion with comma and period.

## Verification limits

The PC runtime was exercised under Linux, CPython 3.10.0 and Pygame 2.6.1 with SDL dummy video. Tests cover clocks and stalls, camera edges, every ordered pairing, mirrored anchors, exact pixel agreement with PNG masters, connected silhouettes, hard coverage, stationary ground contact, pause and half speed, click targets, keyboard input, focus loss, resize, fullscreen restoration and exit. Rendered stills, enlarged pixels and contact sheets were inspected; playback cadence was checked by code, not by watching a physical display.

On the virtual Intel Xeon 2.60 GHz host, a 3,600-frame uncapped run loaded in 236 ms. Mean update, draw and presentation were 0.002, 1.391 and 0.404 ms. Combined mean 1.797 ms, p95 2.020 ms, p99 2.750 ms, peak 3.561 ms; no sample above 16.67 ms. Peak process RSS was about 102 MiB. This is offscreen throughput, not a monitor frame-rate guarantee. Physical playback and input feel, Windows/macOS behavior and Mobile Intel 4 Series hardware are unverified. No remote push was made.