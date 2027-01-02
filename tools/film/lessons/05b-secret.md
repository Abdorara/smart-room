Lessons of 28 December 2026, evening (`secret/`, the suspense Reel with the box of number 5)
- The whole film uses the website's own 3D: `site/sniwa/` is the folder of the website, `box-film.js` is its `box.js` with one change (in `const k = 1024/Math.max(LW, LD)*(...)` the part in brackets is 4.2, so that the picture on the lid is fine enough for close shots). My cameras in the dark, then exactly the camera of the website, so that leaving the phone is one unbroken shot.
- `ui.py` takes the real page of the phone without its canvas on a clear background (`ui.png`). Wait 0.9 s before the picture, the colours of the page change with a transition.
- Darkness: environment at 0.085, one torch (SpotLight, narrow, soft edge) that passes over the gold once in every shot, with the lamp on the far side so that the gold shines towards the camera. The reflections turn slowly (`environmentRotation`).
- Light out of a crack: a bright ring just inside the walls (nobody can see what is in the box) and four small lamps a little outside the crack. Glow: the picture at a quarter of the size, more contrast, blurred, laid over it with `screen`.
- Phone: stands on dark stone, rim lit from behind, the screen lights the table (RectAreaLight) and is mirrored in it with a blur that grows downwards.
- Words on busy pictures stand on a dark plate, words in the dark stand alone.
- Sound: heartbeat that gets faster, clock, two low strings half a tone apart, riser, 0.13 s of silence, then everything at once. `python3 beats.py oriental 8 orient.wav --seed 5 --form AAAD && python3 mix.py orient.wav`.
- Time: 480 pictures in about 27 minutes with two processes (2 moments for a calm picture, 4 for a fast one).
