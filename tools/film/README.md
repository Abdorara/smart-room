# Film tools

Used to render Reels, stories and still designs of realistic 3D scenes on a machine without a GPU (made for Bab Nouar, 26 December 2026).

Setup: copy this folder to the scratch folder, then
`npm init -y && npm i three@0.170.0 @fontsource/lemonada @fontsource/readex-pro @fontsource/rubik @fontsource/el-messiri @fontsource/alexandria @fontsource/krona-one @fontsource/instrument-sans` (and the fonts of the day, added in the list in `lib.js`), and run with `NODE_PATH=$(npm root -g)`.

| File | What it does |
|---|---|
| `lib.js` | Local server and headless Chromium. Serves three.js and the Google Fonts from npm, because the shell cannot reach the CDN |
| `studio.js` | 3D studio: every frame is the average of many passes, each with another point of a soft light, of the sky and of the lens. Gives soft shadows, clean edges and depth of field |
| `prev.js` | Contact sheet of chosen moments: `node prev.js examples/gate.html out.jpg 4 6 0,1.2,2.5` |
| `render.js` | Renders one scene to mp4: `node render.js examples/gate.html 0 3.46 scene1.mp4` |
| `examples/gate.*` | Flower box with two doors that open (story and still design). Needs the photos of `sites/bab-nouar` in `site/` |
| `examples/phone.*`, `bq.js`, `uicap.js` | 3D phone that shows a filmed site, with its 3D object coming out of the screen. Run `uicap.js` from the root first |
| `music.py` | Original music with real instrument samples, in eight styles that loop: `python3 music.py funk 14 out.wav --seed 3`. Styles: funk, oriental, rai, french, italian, house, hiphop, trap. Needs `apt-get update && apt-get install -y fluidsynth fluid-soundfont-gm` and `pip install --break-system-packages mido` |
| `thumbs.js` | Pictures of the websites for the portfolio page (computer and phone). Change the list of sites inside |
| `sfx.py` | Small sounds under the music (string that snaps, click, scroll), then -14 LUFS again |
| `laptop/` | The realistic laptop of the daily website Reel, already rendered (Blender Cycles): `full_room.exr` is the room, `full_s0..5.exr` the light of six parts of the screen, `full_cam.json` the corners of the screen. See below |
| `examples/menu*`, `pz.js`, `still.js` | Folding price list that opens panel by panel, with a 3D pizza (story and still design) |
| `examples/music.py` | The first, synthetic track, with tap and swoosh sounds |

A page must set `self.ready`, `self.timed`, `self.at(seconds)`, `self.passes(seconds)` and `self.S` (the studio).

The laptop Reel (made for Tira Tira, 27 December 2026): about 15 minutes instead of an hour, because the laptop is already rendered
1. Copy `laptop/` to the scratch folder and the site to `site/`. The site needs a mode in which nothing moves by itself (`self.still`) and a function that moves it by a given time (`tira.tick(seconds, draw)` in `sites/tira-tira/shop.js`).
2. `cap-tira-tira.js` is an example of the filming: path of the pointer with natural curves, clicks, scroll, everything on the beats of the music. 60 pictures a second at 1440x900, zoom 1.25 (900 pictures take 6 to 10 minutes). Start in the middle of the strongest moment, and end just before the same moment, so that the film loops.
3. `text.js` writes the line of the series and the pointer.
4. `comp.py 0 225 r1.mp4` and `comp.py 225 450 r2.mp4` at the same time (2 minutes): warps the site onto the screen, lets the average colour of each part of the screen light the keyboard and the desk, blurs the scrolling, adds glow, grain and a small hand-held movement that loops.
5. Join, add the sound, encode at about 11.5 Mbit/s.
To change the laptop, the camera or the room, edit `scene.py` (`pip install bpy` in a venv, 7 pictures, about 25 minutes) and keep the names.

What we learned
- 8 passes are enough for moving shots, 14 with depth of field, 80 for a still. One 1080x1920 frame takes about 4 to 8 seconds, so 300 frames take 20 to 40 minutes. Render scene by scene in the background, and look at contact sheets before the full render.
- Use `MeshLambertMaterial` for paper, cloth and flowers. Standard materials only for metal and glass, with `envMap: S.env`.
- Paper and petals that go black: set `material.shadowSide = FrontSide`, or let a hidden shape cast the shadow.
- Objects that pass through each other show at once in close shots: check every contact sheet for it.
- Keep text between 250 px and 1540 px from the top.
- Encode the joined file again at about 10 Mbit/s, under 25 MB.

Portfolio page
- The public address is https://abdenour-ralmia.vercel.app. Vercel builds it again about one minute after every push to `portfolio-images`. The rules are in `vercel.json` (root of the branch); `.vercelignore` keeps the videos, the log and the tools out of it.
- `portfolio/` holds the front page: `index.html`, `works.js` (one entry for each site, newest first) and `thumbs/`. Each website is a folder in `sites/` and opens at `https://abdenour-ralmia.vercel.app/<id>`.
- To add a site: put its files in `sites/<id>/` (small letters, digits and hyphens; not `portfolio`, `sites`, `thumbs` or `tools`), two pictures in `portfolio/thumbs/` (`<id>-d.jpg` 1200x750 and `<id>-m.jpg` 468x960), and a new first entry in `portfolio/works.js`. The front page itself does not change.
- Relative paths only. In the head, after the title, put the description, og and twitter tags like the other sites, so that the link shows a picture in WhatsApp.
- Check after the push: the commit status of Vercel says success (`gh api repos/Abdorara/smart-room/commits/<sha>/status`), then open the page with a web fetch and one picture with the Picsart media probe. The shell cannot reach vercel.app.
