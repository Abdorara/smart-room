# A website has to be light on a phone

Abdou said on 28 December 2026: the websites lag on the phone and are smooth on the computer. The code took less than 5 ms for each picture; the weight was in the drawing: as many points as on a computer, shadows drawn again for every picture, and drawing without a stop while nothing moved. Tanit even stopped for good at the first scroll on a slow phone (a negative time step).

Every new website with 3D does this before it goes out:

1. Copy `light.js` into the folder of the site. It works only on touch screens and never in the still mode for films, so the computer and the Reels stay the same.
   - `pace(set)`: 1.5 points for each css pixel while something moves, fewer when the phone is slow (it measures), 2 when the picture rests. In the loop: `if (!beat || beat.draw(t, live)) draw()`, with live 2 (moves), 1 (only breathes, 30 pictures a second) or 0 (stands, no drawing at all). A text or a name that changes while everything stands has to make it 2 for a moment.
   - `shadows(THREE, R, lamp, 1024)` before the first picture, then `shade.look(scene, every)` before each drawing: a new shadow only when something has moved.
   - `lean(THREE)` cheaper reflections, `plain(scene)` no lacquer and no velvet, `upload(R, textures)` pictures go to the chip while nothing happens.
2. Pictures and models of half the size for the phone (`-p.webp`, `simplify.mjs` for a GLB).
3. A word drawn on a canvas with a wide blur is made once and kept.
4. A canvas with `position:fixed` gets `height:100lvh` on touch screens and takes its height from `canvas.clientHeight`: the address bar must not change its size in the middle of a scroll.
5. The time step is never negative: `Math.max(0, Math.min(.05, ...))`.
6. `touch-action:pan-y` on everything that turns sideways, so that the thumb can always move the page.
7. Measure: `python3 measure.py /path/to/sites asra sniwa`. On this machine without a graphics chip `gpu` (ms for each picture, only good to compare) stays under 350 while it moves, `drawn` is 0 or about half of the pictures when nobody touches the page, and no line says ERR. `draws.py` shows which draws cost the most. `tour.py` uses every site with real touches.

| ms for each picture | before | after |
|---|---|---|
| Asra | 304 | 217 |
| Bab Nouar | 629 | 375 |
| Chouf | 227 | 97 |
| Karmousa (while it melts) | 57 | 26 |
| Khatwa | 461 | 315 |
| Nawat | 111 | 40 |
| Sakna | 452 | 245, and nothing while it stands |
| Sniwa | 680 | 348 |
| Tanit | 980, then it stopped | 602 |
| Tira Tira | 488 | 307 |
| Layl Abyad (new, no library, 29 December) | | 58 |
| Hdida (new, 29 December) | | 66, and nothing while it stands |

A slow phone gets fewer points on top of that, down to a fifth of the first row. No real phone was at hand for these numbers.
