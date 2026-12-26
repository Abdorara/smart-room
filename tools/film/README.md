# Film tools

Used to render Reels, stories and still designs of realistic 3D scenes on a machine without a GPU (made for Bab Nouar, 26 December 2026).

Setup: copy this folder to the scratch folder, then
`npm init -y && npm i three@0.170.0 @fontsource/lemonada @fontsource/readex-pro` (or the fonts of the day, and add them in `lib.js`), and run with `NODE_PATH=$(npm root -g)`.

| File | What it does |
|---|---|
| `lib.js` | Local server and headless Chromium. Serves three.js and the Google Fonts from npm, because the shell cannot reach the CDN |
| `studio.js` | 3D studio: every frame is the average of many passes, each with another point of a soft light, of the sky and of the lens. Gives soft shadows, clean edges and depth of field |
| `prev.js` | Contact sheet of chosen moments: `node prev.js examples/gate.html out.jpg 4 6 0,1.2,2.5` |
| `render.js` | Renders one scene to mp4: `node render.js examples/gate.html 0 3.46 scene1.mp4` |
| `examples/gate.*` | Flower box with two doors that open (story and still design). Needs the photos of `sites/bab-nouar` in `site/` |
| `examples/phone.*`, `bq.js`, `uicap.js` | 3D phone that shows a filmed site, with its 3D object coming out of the screen. Run `uicap.js` from the root first |
| `examples/music.py` | Beat, chords, bass and tap sounds made in code, then brought to -14 LUFS |

A page must set `self.ready`, `self.timed`, `self.at(seconds)`, `self.passes(seconds)` and `self.S` (the studio).

What we learned
- 8 passes are enough for moving shots, 14 with depth of field, 80 for a still. One 1080x1920 frame takes about 4 to 8 seconds, so 300 frames take 20 to 40 minutes. Render scene by scene in the background, and look at contact sheets before the full render.
- Use `MeshLambertMaterial` for paper, cloth and flowers. Standard materials only for metal and glass, with `envMap: S.env`.
- Paper and petals that go black: set `material.shadowSide = FrontSide`, or let a hidden shape cast the shadow.
- Objects that pass through each other show at once in close shots: check every contact sheet for it.
- Keep text between 250 px and 1540 px from the top.
- Encode the joined file again at about 10 Mbit/s, under 25 MB.
