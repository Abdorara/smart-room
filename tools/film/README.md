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
| `beats.py` | Fuller tracks (27 December; `afro`, afro house with a wooden log bass, since 28 December): drums, bass and plucks made from scratch, chords from samples, the chords breathe with the kick, balanced for phone speakers: `python3 beats.py house 12 out.wav --seed 3 --form AABCAD`. Styles: house, lofi (the hiphop of the plan), trap, italo (Italian summer at 120 bpm: strummed guitar, accordion, a tremolo tune, claps; made 28 December). One letter for each bar: A everything, B break, C build-up, D fill that leads back to the start. Prefer it to `music.py` for these styles; new styles are one function each |
| `headphones/` | "What is inside": realistic exploded headphones in Blender (Cycles). See below |
| `twin/` | Computer and phone in step on a wall that reacts (website 1 of 100). See below |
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

The twin Reel (made for Karmousa, 27 December 2026): 3 minutes of rendering for 12 seconds
1. Working folder: `site/` (the website) and `film/` (these files) side by side. Run from `film/`.
2. The website runs in two frames, 1440x900 and 390x864, on one clock. It has to offer, when `self.still` is set: `ready` (promise), `tick(seconds)` (moves the clock without drawing), `paint()` (draws), and one function for each action (`karmousa.pick`, `eat`, `wheel` in `sites/karmousa/shop.js`). Nothing may move with CSS transitions while it is filmed.
3. In `twin.html` change: the list `LAND` (second at which each action lands, always on a beat), the colours `C` of the wall, the line, the keyword, and `advance` (which function an action calls, and where the pointer has to be). The wall reads its shader from the website; for another shop write another reaction of the wall (light, shadow, dust, water), not the melting again.
4. `PHASE` in `film.py` and `mixsnd.py` is the second of the loop at which the film begins: the strongest moment. The loop runs twice before it is filmed, so the end meets the beginning.
5. `python3 film.py sheet 0,1,2.5 ` writes stills `s_*.jpg`. `python3 film.py run 0 180 8411 fr & python3 film.py run 180 360 8412 fr` renders (3 moments for each frame, that is the motion blur). `mixsnd.py` puts the sounds of the object under the track of `beats.py`.
6. `film2.py page.html sheet|run ...` films any page that offers `go()` and `frame(seconds)`; `story.html` (tower of scoops that falls over) is an example.
7. For "Phone close" and "Builds itself" keep one frame, make it large, and hide the other.

"What is inside" (made for the headphones, 27 December 2026)
1. `pip install bpy` in a venv. `tex.py` and `leather.py` draw the pictures of the circuit board, the battery and the leather. `model.py` has the helpers (`lathe`, `box`, `tube`, `sweep`, `hexgrille`, `scatter`) and the parts, `scene.py` the light, the background and the assembly.
2. `anim.py` (Reel) and `story.py` (story) hold the moments of every part and of the camera in beats. Contact sheet: `python anim.py sheet 200 0,1.5,3 3 sheet.jpg` (2 seconds for each picture).
3. `rf.py fr 360` renders the frames (900x1600, 8 samples, motion blur, about 20 seconds each on 2 processors, so 12 seconds of film take 2 hours; begin with it, before the other pieces). It goes on where it stopped. Now and then a frame comes out with black leather: `odd.py fr` lists the frames that differ from both neighbours (more than 300 points means a fault). Delete them and start `rf.py` again.
4. `anc.py` writes where each part is on the screen, `comp1.py` (Reel) and `comp2.py` (story) draw the text and the names of the parts and encode. They need `bg600.ttf` and `bg700.ttf` (Bricolage Grotesque from @fontsource, turned into ttf with fontTools).
For the next object keep the helpers, the light and the timing, and change the palette, the background, the direction of the opening and the camera.

What we learned
- Procedural leather made the render 35 percent slower. A small tileable picture with box projection looks the same.
- Any website can be filmed without changing it: `laptop/cap-nawat.js` gives the page its own clock (requestAnimationFrame and performance.now). The fourth value in `cursor.json` must be how far the page really moves on the screen (nothing while a scene is pinned), otherwise the scroll blur shows double letters.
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
- Before the push: `python3 tools/safe/lock.py`, then `python3 tools/safe/attack.py sites <id>` (see `tools/safe/README.md`).
- Check after the push: the commit status of Vercel says success (`gh api repos/Abdorara/smart-room/commits/<sha>/status`), then open the page with a web fetch and one picture with the Picsart media probe. The shell cannot reach vercel.app.

Lessons of 27 December 2026 (Sakna and the lock)
- The laptop form for a site with real 3D: `laptop/cap-sakna.py` films it (1200x750 at 1.5, so that the words on the screen are larger; `comp.py` then needs `k=1.5` for the pointer), `laptop/text-sakna.py` writes the line, a picture with the keyword goes over the finished film with ffmpeg. `pip install --break-system-packages OpenEXR` first.
- A whole house with baked light: `tools/house/` (`house.py` model, `bake.py 24` light of sky and lamps in 7 minutes, `pack.py` small files for the page, `sunhours.py` sun in each room). Keep the light in two maps, sky and lamps, and one page can show every hour.
- See-through plastic in three.js: `transmission:1, roughness:0, ior:1.15`. A higher ior blurs what stands behind it. Metal looks like wood when the lines of the brush are coarse and orange: fine lines, pale brass `#f0cd7c`.
- `studio.js` in `lock/` takes a third value in `render(N, seed, step)`: `step(u)` moves the scene between the passes, that is real motion blur. `lock/film.py run f0 f1 port dir 8` renders, about 12 pictures a minute with two processes.
- The sound encoder of ffmpeg can add a loud click at the start: always `-aac_coder fast -b:a 256k`, then check the peak with ebur128. `enc.sh` does it.
- `blend60.py` makes 30 soft pictures a second out of 60 sharp ones.
- To see whether a post is really online, without signing in: open https://www.instagram.com/abdou._____.r_/embed/ in the cloud browser. It shows the last six posts, the number of posts and the followers. If the publishing tool answers with an error, look there first and never send the post again before that.
- Every site with real 3D needs a second way for devices without WebGL: Sakna failed completely there until the start of the renderer was put in a `try` and pictures of the model (`tools/house/stills.py`, `still-*.webp`) took its place. Test it with the flags `--disable-gpu --disable-webgl --disable-3d-apis`, and look at the live page in the cloud browser, which has no WebGL, before the Reel goes out.
- A chosen button must not change with the mouse over it: `:hover` only on `:not([aria-pressed=true])` and inside `@media(hover:hover)`.

Lessons of 28 December 2026 (Asra, number 3)
- `twin/film3.py` is the newer camera: `python3 film3.py asra.html sheet 0,1,2 2.24` (stills, last value is the phase) and `python3 film3.py asra.html run 0 180 8411 fr 2.24` (frames). It serves three.js from npm in place of the CDN, so it films sites with real 3D. Set THREE_DIR to `node_modules/three/`. 360 frames with three 3D scenes take 16 minutes with two processes.
- The wall behind the devices can be the 3D scene of the site itself: `asra.html` loads `glass.js`, changes a few lines in memory (no fruit, stream at the side) and draws it at 1080x1920. `story-asra.html` does the same with fruit that floats.
- Join numbered pictures with `enc2.sh frames mix.wav out.mp4 12`. A list for the concat filter reads pictures at 25 a second and drops one in six.
- Juice in a glass: waves on a small grid, a wall in front with the colours of a small fluid (72x40 cells), the same scene drawn upside down as the reflection. All in `sites/asra/glass.js`, about 1 ms of work for each frame.
- Citrus: half a ball with a photo of the cut face. `tools/bottle/fruit.py` turns a photo of a slice into a perfect circle. The squeeze is a few lines in the vertex shader (`dfm`).
- Scroll as an amount: scrolling back must not play the squeeze backwards. It drinks: the level falls and the hand opens (`letGo` in `shop.js`).
- `tools/bottle/`: glass bottle with juice, label and cold drops in Blender. `label.py` makes the labels from the site, `shelf.py` the pictures for the site, `poster.py` the post. The juice lets coloured light through to the ground. Render the large picture alone, not together with a film: they fight for the two processors.
- Position `inset-inline-end` follows the direction of the element itself. In Arabic an element with `direction:ltr` needs `left:0;right:auto` written out.
- `tools/film/examples/site-test/`: widths in three languages, real touches, keyboard, reduced motion and no 3D.
- Check an invented name with one search first: Tchina, the name in the plan, is a juice brand in Algeria.
- A wet cut face in the sun: when its normal lies halfway between the sun and the camera it turns white. Turn the fruit 30 degrees, and render only that corner again (`use_border`) instead of the whole picture.

Lessons of 28 December 2026 (Khatwa, number 4)
- `tools/sneaker/` makes a realistic sneaker out of formulas, in about ten seconds. `last.py` is the shoe last as one smooth function (length, width and height curves), `cut.py` cuts any panel out of it with rounded edges, real thickness, a back side and stitches that follow the edge, `parts.py` is the shoe in twelve parts. The same way works for a bag, a glove, a saddle, a helmet: one smooth body, then panels. Run: `python -m venv v; v/bin/pip install bpy numpy scipy scikit-image pillow trimesh embreex fast-simplification fonttools brotli`, then `v/bin/python shoe/parts.py 1.0 shoe/parts2.pkl` (film) and `parts.py 3.2 shoe/web.pkl` (web). The scripts expect the folders `shoe/` (these files), `tex/`, `fonts/`, `site/` side by side.
- For the web do not reduce a fine mesh, the edges get ragged: make a coarser one from the same formulas. `pack.py` writes one small file (2.3 MB, 187,000 triangles) with the light of the open and of the closed shoe baked in; points that lie under another layer take the light of their neighbours, otherwise a dark seam shows.
- `sites/khatwa/sneaker.js`: grain laid on from three sides in the shader, colours that flood a part from the touched point, springs for opening and closing, and `at(x, y)` that finds the part under a finger by drawing the numbers of the parts into 17x17 pixels.
- Form "Out of the screen" (`khatwa/reel1.py`): phone and object in Blender, the screen is a hole (Holdout), the filmed site goes in afterwards (`cap1.py` films the site, `comp1.py` joins). The circle of colour runs over the phone and the wall together, because both use the same centre and the same curve. The object enters the phone by getting smaller and flat.
- Blender speed on two processors: 6 samples, `use_light_tree=False`, `denoising_prefilter='ACCURATE'` (keeps the cloth texture, FAST wipes it out), 1 diffuse bounce, 864x1536 enlarged to 1080x1920: 15 to 19 seconds a picture. Plan 110 minutes for 12 seconds, and stop testing in the browser meanwhile: it halves the speed. `pkill -STOP` and `-CONT` pause a render.
- View transform "Khronos PBR Neutral" keeps brand colours true, AgX turns electric blue into cornflower.
- Two surfaces in the same place make black slits in Cycles: let them end where the other begins.
- The page fetch tool may wait for a permission that nobody gives in a scheduled run: the commit status and the media probe of two pictures are enough.
- `khatwa/snd2.py`: every part that lands brings one more instrument (`enter` in the style `afro`).

Lessons of 28 December 2026 (Sniwa, number 5)
- `tools/sweets/`: six Algerian sweets as dense meshes with a colour for every point (`python3 sweets.py`), the light mesh with three pictures for the page (`bake.py baklawa 1536 24`, about 50 seconds for each), `pack.py` small files, `thumbs.py` pictures on a clear background, `boxb.py` the same box as on the page, `poster.py 72 100` the A or B picture (40 minutes next to other work, `poster.py 10 34 pv.png` is a preview in 30 seconds), `stack.py` one box in a parallel view for piles. The photos (Adobe Stock 387813934 baklava, 468908055 almonds, 242566917 pistachio) are not in the repo, because it is public: put them in `src/` as `bak.jpg`, `almond.jpg`, `pist.jpg`.
- Baking gives black where a face looks inwards. The sum of the volumes of all faces shows it: turn the part around when it is negative (`M.add` in `sweets.py`). Light inside the paste (subsurface) makes baking six times slower and adds almost nothing: leave it out.
- Letters of icing sugar on the table: `sites/sniwa/box.js`, function `sugar`. A word drawn on a canvas (sharp in red, blurred in green), grains from a small noise picture, relief from the same value. The old word is blown away, the new one falls from above.
- The page scroll is the number of pieces. A tap moves the scroll by one piece with `behavior:'instant'`, nothing jumps because the scene is pinned, and both ways of using the page always agree. The height of the pinned part has to be in the CSS from the start, or a reload lands somewhere else.
- Colours on the table come out lighter than their code, by about a quarter. For white words keep the code darker (`#a8230e`, not `#d23a1c`).
- Film: `laptop/cap-sniwa.py f0 f1 1` films 720 pictures in 14 minutes with two processes, `comp-sniwa.py` starts at another second (`OFF`), so the first picture is the lid coming down. `reel-sniwa.sh 1.05` adds the keyword and the sound. `story/` films any page that offers `frame(seconds)`.
- `beats.py oriental 12 out.wav --seed 1 --form AABAAD`: maqsum drums, lute and dulcimer, claps. Use it instead of the style in `music.py`.

Lessons of 28 December 2026, evening (`secret/`, the suspense Reel with the box of number 5)
- The whole film uses the website's own 3D: `site/sniwa/` is the folder of the website, `box-film.js` is its `box.js` with one change (in `const k = 1024/Math.max(LW, LD)*(...)` the part in brackets is 4.2, so that the picture on the lid is fine enough for close shots). My cameras in the dark, then exactly the camera of the website, so that leaving the phone is one unbroken shot.
- `ui.py` takes the real page of the phone without its canvas on a clear background (`ui.png`). Wait 0.9 s before the picture, the colours of the page change with a transition.
- Darkness: environment at 0.085, one torch (SpotLight, narrow, soft edge) that passes over the gold once in every shot, with the lamp on the far side so that the gold shines towards the camera. The reflections turn slowly (`environmentRotation`).
- Light out of a crack: a bright ring just inside the walls (nobody can see what is in the box) and four small lamps a little outside the crack. Glow: the picture at a quarter of the size, more contrast, blurred, laid over it with `screen`.
- Phone: stands on dark stone, rim lit from behind, the screen lights the table (RectAreaLight) and is mirrored in it with a blur that grows downwards.
- Words on busy pictures stand on a dark plate, words in the dark stand alone.
- Sound: heartbeat that gets faster, clock, two low strings half a tone apart, riser, 0.13 s of silence, then everything at once. `python3 beats.py oriental 8 orient.wav --seed 5 --form AAAD && python3 mix.py orient.wav`.
- Time: 480 pictures in about 27 minutes with two processes (2 moments for a calm picture, 4 for a fast one).

Lessons of 29 December 2026 (Layl Abyad, number 7): everything in `layl/`
- A site without any library: `sites/layl-abyad/mist.js` (28 KB) is a small fluid (WebGL 2) and a glass bottle that is worked out for every point: rounded block, ball of perfume, metal head, with the real angles of glass and the colour from the length of the way through the liquid. It is lighter for a phone than a model in three.js, has no picture to load and can be drawn at any size, so the site, the Reel, the story and the small pictures use the same bottle. For another product with simple shapes (glass, stone, water, candle) change the shapes in `bottle()`.
- Letters of mist: the word is a mask, the mist that passes stays where the letters are and dies elsewhere. `soft` rounds the letters (Arabic needs 1 less and a lighter weight, 500, or the teeth of the letter sin close up), `shade` is the shadow inside, `loose` how fast old mist goes. For words that must be read at once: `spray()`, then `S.writeT = 9; S.tw = .1`.
- Film: the page itself is filmed. `film.html` holds the dark shots (same engine, own camera: `S.view`, `S.bare` shows the ball alone, `S.mg` is moonlight on the mist) and the real site in a frame inside the phone. `python3 film.py sheet 0,1,2` for stills, `python3 film.py run 0 252 fr` and `run 252 468 fr` at the same time: 468 pictures in 6 minutes. `PAGE=story` films the story. Several moments for one picture only while the camera moves fast (`moments`).
- The phone is two pictures from Blender (`phone.py`): the room, and the light that the screen gives. They are tinted with the colour of the page. Use them again for any "Phone" or "Builds itself" Reel: the screen is 560 x 1212 at 260, 560.
- `valse.py`: a night waltz (accordion, guitar, double bass, brushes, soft kick) with a music box for the dark part: `python3 valse.py 15.6 out.wav --form MMMMMMCAAAAAD --seed 1`. One bar is 1.2 s when the length is bars x 1.2.
- Coloured light on the ground (`light.py`, `groundmap.py`, `poster.py`): the sun is traced through the bottle in numpy in one minute, the result is the light of the ground in Blender. Without this Cycles needs hours for the same light.
- Google Maps was not among the tools of this run. Shops came from a directory of Oran found with a web search.


Lessons of 29 December 2026 (Hdida, number 6): everything in `hdida/`
- `sites/hdida/bar.js` is a whole barbell without a model file: profiles turned on a lathe (`lathe`, `smooth` makes the round edges), faces with our own lettering from `tex.py` (numpy: colour, relief, roughness, chalk in the corners), a dark seam where two plates touch, the shade of the ground worked out for a cylinder, chalk dust, a bar that bends. The same way works for wheels, pots, watches, lamps, bottles. 2.7 MB with all pictures.
- Steel: black cards beside the bright lamps in the studio (`studio`), a little `anisotropy`, and `envMap` on the material itself, so that metal can be brighter than the rest. Without the black cards it looks like plastic.
- The page is loaded like the bar: one `.slab` of colour for each plate, the new one slides in at the moment the plate lands and brings its own number with it. The type gains weight with the bar (Anybody, `wght` and `wdth` fitted to the width of the page).
- The scroll is the lift: the pinned part is as long as the bar is heavy, and the bar follows late. No gesture fights with the scroll of the phone.
- Springs in fixed small steps (`tick` cuts the time into 1/90 s). With one step for each picture a slow phone made them explode and the page went blank. The still mode did not show it, only the live test did.
- Many small meshes cost more than triangles: ten bolts for each plate as one mesh brought the page from 105 to 63 ms for each picture.
- Dark shots: `dark.js` has the lens as a disc. When the camera moves by `a`, the window of the picture moves by `-a*P/d` in x and `+a*P/d` in y. With the wrong sign everything is doubled: look at one full frame, not only at the small sheet.
- `film.js`: the page in the phone and the big bar behind it get the same calls on the same clock, so they stay in step. `run.py page f0 f1 dir port` renders any page with `frame(t, i, n)` and `moments(t)`. Start two at the same time.
- `film2.js` puts a phone with a drawn page (`page2.html`, one picture for each part) into the 3D scene, cut off at the floor with a clipping plane.
- `mixr.py`: iron, rubber, dial, breath, strain and the three lamps of a good lift, all made from scratch.
- `web.py` films the whole website on a computer screen (`python3 film/web.py sheet 0,1,2`, then `run 0 720 frw 8341` and `run 720 1440 frw 8342` at the same time, about 12 minutes). The stops of the scroll are worked out after the last plate is on, because the height of the page changes with the weight: when a second process starts in the middle, let it play up to its first picture before it asks for a stop.


Lessons of 29 December 2026 (Lamaa, number 8): `tools/car/` and `lamaa/`
- `tools/car/body.py` makes a whole car out of a few curves: side, top and front view cut one block with soft edges, fenders and cabin are melted on, then doors, windows, chrome lines and wheel arches are small heights on that surface. The triangles get smaller only near the lines (5 million, 2.5 minutes). Smooth the curves (`sm=3.5`), otherwise the edge of a reflection trembles. `scene.py` has chrome, glass, lamps, wheels and a cabin. The same way works for a van, a scooter, a kettle.
- **One picture holds three lamps.** The lamps are pure red, green and blue and all materials are grey, so the red channel is the light of the first lamp alone. The page mixes them again in any strength. `plates.py` renders for each view: everything white (the light on dust and paint), real materials with black paint (chrome, glass, reflections), its own lamps, and places and normals without any light. `pack.py` turns them into small AVIF pictures (4:4:4, or the channels run into each other). A view for the phone weighs 230 KB, with path-traced quality, and every colour of paint and every amount of dust is worked out live. For another product: one view, the same four renders, another reaction in the shader.
- `sites/lamaa/wash.js`: the mask of the finger (`STEP`) and the picture (`DRAW`). Outside of the picture the page goes on by itself, so the picture may be smaller than the page.
- A canvas that is covered at the bottom by an opaque bar lost its top in screenshots. Give the canvas only the height that can be seen: also lighter for a phone.
- Only one Blender at a time with this model (2.7 GB), and `pack.py` not beside two other programs: the machine has 8 GB and kills without a word.
- A lamp behind the wall of the studio gives a black channel and no error. Look at the 99% values that `pack.py` prints.
- Film: `film.js` (three close shots with the shader of the site), `page8.js` and `cap8.py` (the site itself), `comp8.py` (laptop, and the way out of the headlight: the round lamp keeps its place and size through the cut), `final8.py` (words, sand, colour), `mix8.py`. `run.py page t0 t1 dir port 0,1,2` writes stills.
- `beats.py funk` and `beats.py rai` are new.


Lessons of 29 December 2026, evening (`pump/`, the first Reel that explains a mechanism and falls into the website; number 7)
- The rule is in `plan-100.md`, "First show how the real thing works, then fall into the website". One film, two contexts: `pump.js` (three.js) draws the mechanism on a canvas with a clear background, the real website stands behind it in a frame. The hole of the nozzle has nothing behind it, so the page is seen through it and flying through the hole is the join. At the end a line of light cuts the bottle of the website open, and the first picture is there again (`headBox` gives the place and the size of the spray head, the page is moved until its own head covers it).
- Cut models: `turn(outline)` turns an outline in millimetres by half a circle (rounded corners with their own normals), `cut(outline)` closes both halves with a thin plate with round edges and the marks of a saw (bump). Without the round edges and the marks it looks like a drawing. Every part has its own strong colour, metal and glass stay real. For the next mechanisms (hub, watch, chair, mill) only the outlines and the movements change.
- Everything moves by one value (`press(t)`), the parts follow by contact: spring, piston, windows of the stem, level of the liquid. Check the order against how it really works before building.
- Orange turns into salmon pink when it is too bright: darker colour (`#d88e00`), less glow of its own.
- The swirl: waves are made in the shader from angle and logarithm of the radius, so they turn and run inwards without end.
- `python3 film2.py sheet 0,3,5.4 7 1` for stills, `run 0 468 fr 7 8721` for the film (about 45 minutes with one process; the pump takes 5 to 9 s a picture, the website 2). `mixp.py`: steel ball, spring, liquid that climbs, swirl from left to right, all from scratch; the music is `valse.py 15.6 val.wav --form MMMMMMCAAAAAD --seed 7 --tune 1`.
- Put `sites/layl-abyad`, the two room pictures of `layl/` and the AR mark beside these files in one folder `site/`.



Lessons of 2 January 2027 (Tarf, number 9): `tools/bread/` and `tarf/`
- **A photo becomes a 3D object.** `tools/bread/fit.py` fits a smooth shape (length, width and height curves, `shape.py`) and a camera to the outline of one photo of a loaf, 4 points of error at 2000. `bake.py` then reads the crust out of the photo for every place of the shape, mirrors it where the photo sees nothing, and takes half of the light of the photo out. The result is a real crust that can be turned by 15 degrees and lit again. The same way works for fruit, stones, cushions, cheese, soap, shoes: everything that is round and has one good photo on white.
- Faces of a cut: the outline of each slice in its photo is laid on one common outline (`face`, by angle and distance from the middle), so six photos of six breads fit the same loaf. For a slice of another shape (`khal`) take the middle out of it and paint the edge.
- `sites/tarf/bread.js`: the mesh of every slice is made at the moment of the cut, the crust goes on without a seam because only the place in the picture moves. Crumb: nine steps of depth out of the brightness of the photo (`hole`). `ST.eye` brings the camera into one hole, `ST.p` and `ST.saw` are depth and stroke of the knife, `line()` gives the blade on the screen.
- The page is cut by the same line: two layers with colour and name, the upper one has `clip-path` with the line of the blade. In the film the wall gets the same line, and so do the words (two copies with the two colours).
- Cuts that follow each other faster than the crust changes its colour left the old bread on the face. The still pictures did not show it, only the film with one cut a second did: always test a movement at the speed of the beat.
- After a drag with the mouse the browser still sends a click: remember that the hand was there (`run.mute`).
- `tarf/foam.py` and `dough.py`: a dough cut open, in Blender. Bubbles as distances in a grid, the wall between two bubbles is half of the difference of the two nearest (real foam), marching cubes for every picture, translucent walls with a lamp below. 576x1024, 10 samples: 10 to 25 s a picture. Every second picture is rendered, `between.py` makes the others with optical flow (run it inside the folder `film/`).
- `tarf/film.html` and `run.py`: one page holds the Blender pictures, both devices, wall and words; 420 pictures in 9 minutes with two processes. `PAGE=story` films the story.
- `beats.py manouche`: gypsy jazz with two guitars, bass, brushes, accordion and clarinet. Letters: M night (vibraphone, clock, heart), H half night, A cafe, D end.
- `tools/bread/bag.py`: a printed paper bag with folds, real slices as zeros, in the sun of a window. 2160x2700 in 4 minutes. `ROOM=1` leaves the bag out.
- The machine has no rsync. In a chain with `&&` one missing program stops everything after it, also the log line: look at `git status` before the post goes out.
- Google Maps was not among the tools. Shops came from goafricaonline.com/dz (bakeries, pages 2 and 5).
- The runs of 30 December to 1 January failed because the usage limit of the account was reached, so nothing was made on these days.


Lessons of 2 January 2027 (Dawra, number 10): `tools/bike/` and `dawra/`
- **A whole bicycle out of numbers.** `sites/dawra/frame.js` holds five real geometries (stack, reach, angles, chain stay, wheel, teeth: the wheelbase and the 108 links of the chain come out right). Every bike has the same tubes with the same number of points, so one turns into the other point by point: `bike.js` mixes them by the place where the joint of two roads stands (`build`), the front wheel changes first, the back wheel last. 190 KB of code, no model file. The same way works for everything that exists in several shapes: chairs, glasses, lamps, bags, bottles, knives.
- The world is one long strip of road, `S.s` metres. Wall, name, road and bike all follow from this one number. The roads are five photos of the ground in one array texture (`roads.py` makes them repeat: the cut follows the path where both sides differ least).
- Tyres, knobs and side walls are made in the shader from two angles. When a round thing looks dull and dark, its faces are turned inside out: swap two corners of each triangle.
- The page: a pinned stage with the bike, and panels that pass below it. Each panel has its own camera (whole bike, saddle with a tape, extras, hub). `wantView` turns the scroll into a number from 0 to 3.
- An opaque bar over the top of a canvas made the browser lose the lower part of it in pictures. 98.5 percent of the colour is enough to stop that.
- A capital I with serifs was read as a T. `write` in `bike.js` draws a plain bar in its place.
- `dawra/hub.py` (Blender 5, `pip install bpy`): the inside of a freewheel. The pawls are not animated by hand: `track` lets the spring push each tip out until it touches the ramp, so every fall is at the right moment (on the beat) and the bite is a real contact. 648x1152, 14 samples, motion blur: 21 s a picture alone, 42 s beside another program. Start it first, it takes more than an hour for 6 seconds.
- `dawra/film10.html`: the phone is a real window. The 3D scene is drawn once at 1080x1920 behind it, with the camera of the page (`setViewOffset` takes the part of the picture outside of the screen), and the page in the phone is see-through. So the road and the wall go on around the phone, and leaving the page needs no cut.
- Fast spokes need 11 moments for each picture, and not more than 8 radians a second, or the blur falls apart into single lines.
- `dawra/film20.html`: ten websites as cards in the spokes of a wheel, for the look back at number 10.
- New in `beats.py`: `surf` (guitar on one string with the spring echo of an old amplifier, toms, 120 bpm; letters A, R roll, S stops, D).
- At the cut from the dark to the light a bicycle bell rings (`bell` in `mix10.py`): one real sound of the thing marks the surprise.


Lessons of 2 January 2027 (Dqiqa, number 11): `sites/dqiqa/gear.js`, `watch.js`, `tools/watch/` and `dqiqa/`
- **A whole watch out of numbers, and its time is real.** `gear.js` has the train of a hand wound watch: 76/12, 80/10, 75/10 and 70/7 teeth, an escape wheel with 15 teeth, five beats a second. Every wheel is turned from the one before it (`gear`), so the teeth always stand in each other's gaps, and the small hand, the minute hand and the wheels agree with the clock of the visitor. `beat(t)` gives balance, anchor and tooth for any moment (unlock, push, drop), so slow motion is only another clock.
- `plate(outline, holes, z0, z1, bevel)` makes every flat part with a round polished edge, `cutout(distance, ...)` makes bridges out of circles and bars that melt together, `lathe` the round ones. 130,000 triangles, no model file, the whole site is 0.8 MB. The same way works for locks, toys, lamps, tools, kitchen machines.
- **Light without a picture of a room**: `env()` in `watch.js` is a studio of four soft boxes worked out for each point. Small parts are mirrored in each other with a trick: the movement is drawn once from above as a picture of heights and colours (`heights`), and every reflection walks over that picture (`trace`). That gives dark gaps between the parts and looks like a path tracer, 0.17 s for a million points on this machine, a third of the site before.
- Steel that lies flat and mirrors the big soft box is a white hole: turn the lamps (`U.uEnv`), not the brightness.
- `many.js`: one picture out of many, each with another point of the lens, the pixel and the moment. 12 are enough for a film, 24 to 40 for a still.
- Names bent round the watch: `tools/watch/ring.py` bends every outline, letters and Arabic words too. In Kufam the first two letters of a word with lam and ha need a long line between them, or nobody can read them.
- The big hand of the page: two layers, the new one is cut by a polygon that opens like a sector, the shader of the watch cuts by the same angle, every word changes when the hand passes it. In the film the hand of the computer goes on over the wall.
- `self.go` in `wait_for_function` is called by Playwright: write `!!self.go`. A comment with `//` inside a long line kills the rest of the line, also the closing bracket.
- The music `beats.py horloge` runs at 75 bpm: five ticks a second are the sixteenths, so the watch is the hi-hat. Trap at 150 bpm fits too.
- `film.py film11 run 0 125 fr 8421 12` and `run 125 384 fr 8422 12` at the same time: 45 minutes. `story11`, `post.py pics`, `post.py cards name`. Folder: `srv.py`, `t.html` (copy of `still.html`), `node_modules`, `film` as a link to `tools/film/dqiqa`.
