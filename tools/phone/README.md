# A website is quick on a phone and looks as good as on the computer

Abdou said on 28 December 2026: the websites lag on the phone and are smooth on the computer. That evening they were made lighter, and on 29 December he said: now the quality of the pictures is cheap, the quality has to stay. Both hold for every website: **quick, and nothing less to see than on the computer.**

What was wrong with the first repair: while a page only breathed (a slow turn, mist, a hand that waits) it never went back to all its points, a slow start left it with a fifth of the points for the whole visit, and lacquer, soft shadows, half of the picture size and the fine car were taken from every phone, also from strong ones.

What costs nothing to the eye, so every phone gets it:
- no drawing while nothing moves, 30 pictures a second while it only breathes;
- a shadow drawn again only when something has moved, read 9 times with a soft edge in place of 25;
- pictures go to the chip one by one, words with a wide blur are made once.

What the eye sees is never taken away beforehand: lacquer, velvet, both readings of the mirror, full pictures, fine models, soft shadows. Only a chip that has proved too slow with the fewest points (`weak`, remembered for three days) leaves them out.

Every new website with 3D does this before it goes out:

1. Copy `light.js` into the folder of the site. It works only on touch screens and never in the still mode for films.
   - `pace(set)`: resting 3 points for each css pixel, breathing 2.5, moving 2. It measures: slower than 45 pictures a second and it takes fewer points for the movement (1.76, 1.54, 1.34, never less), quick again and it takes them back. Do not pass smaller numbers. In the loop: `if (!beat || beat.draw(t, live)) draw()`, with live 2 (moves), 1 (only breathes) or 0 (stands). Take care that live really falls to 1 or 0 when the hand is away, otherwise the page never gets sharp.
   - `shadows(THREE, R, lamp, 1024, wide)` before the first picture (1024 only for a weak chip, wide 1 to 2.5 for the softness of the computer), then `shade.look(scene, every)` before each drawing.
   - `plain(scene)` and `lean(THREE)` do something only on a weak chip. In your own code ask `weak`, not `phone`, before you leave something out.
2. Small pictures (`-p.webp`) only so that the page opens quickly: `finer(R, [[texture, address of the full picture]], redraw)` puts the full ones in as soon as they are here.
3. A canvas with `position:fixed` gets `height:100lvh` on touch screens and takes its height from `canvas.clientHeight`: the address bar must not change its size in the middle of a scroll.
4. The time step is never negative: `Math.max(0, Math.min(.05, ...))`.
5. `touch-action:pan-y` on everything that turns sideways, so that the thumb can always move the page.
6. Look: `python3 snap.py /path/to/sites tag site ...` takes the first screen as a phone with 3 points sees it. Put a detail of it beside the same detail of the computer: edges, letters, reflections, shadows. Then measure: `python3 measure.py /path/to/sites site ...` (`gpu` is only good to compare, `drawn` is 0 or about half when nobody touches the page, no line says ERR). `node pace-test.mjs` shows how `light.js` answers strong and weak phones.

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
| Dawra (new, 2 January 2027; Khatwa had 321 to 331 in the same measurement) | | 166 to 193, and nothing while it stands |

A slow phone gets fewer points on top of that, down to a fifth of the first row. No real phone was at hand for these numbers.

`snap.py` and `measure.py` look for three.js in `/home/claude/k/node_modules`: make a link there to the folder where it was installed (`ln -sfn /home/claude/w/node_modules /home/claude/k/node_modules`).
