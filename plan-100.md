# 100 websites, 200 posts

Abdou asked for this plan on 27 December 2026. He sent three Instagram pieces that he likes and asked for 100 websites in that style or better, 100 posts of them, and 100 more posts that are creative. It replaces the older "Plan of the week" in `instagram-log.md`. The websites, their Reels and their captions are in English. The pieces that speak to the shop owner (the second post of every number) are in Algerian Darija since 28 December 2026: see "The language of the owner pieces". The table is in Arabic because he reads it too. He also has it as a sheet of his own.

## How the work is shared

- **Pace since 2 January 2027, chosen by Abdou: three websites on 3 January, then TWO a day from 4 January.** Number 100 comes on 15 February 2027. Why: from 30 December to 1 January every task failed because the usage limit of his account was reached (13 websites in four days, although usage counted only half during a holiday promotion that ends on 4 January at 01:00 Algiers time). No number was lost, the dates in the table moved.
- Two tasks: 05:35 takes the lowest odd number whose state is not `published`, 08:13 the lowest even one. The afternoon task (13:39) works for the last time on 3 January and takes the lowest number that is still free; it writes `in progress` in the state before it begins, and empties it again if it cannot finish. A number is never skipped: if one is not good enough today, it is made tomorrow. One excellent website is worth more than two ordinary ones.
- When a day is missed, nothing is made twice as fast afterwards: the next run simply takes the next number. If the limit is reached again, tell him and propose one website a day.
- Every run works by "Spend less, same quality" in `tools/film/README.md`.
- On Sunday look at the numbers: if four posts a day bring fewer views for each one than before, say so and propose one website a day.
- Every number has two posts. The first is the website Reel in the form named in the table. The second is the piece in the column "Second post": an image or a carousel for odd numbers, a Reel for even numbers.
- After publishing, change the state in the table here (`published`, with the date and the folder of the website) and in the sheet.

## Quick on a phone, and as good to look at as on the computer (28 and 29 December 2026, Abdou asked for both)

He opens the websites on his phone. First they lagged there, then, after they had been made lighter, the quality of the pictures looked cheap: "the quality has to stay". So before a new website goes out it follows `tools/phone/README.md`: the newest `light.js` in its folder, full pictures and full materials for every phone that can carry them, sharp again as soon as the hand is away, and a look at a detail on the phone beside the same detail on the computer. This is as important as the movement itself.

## Safe for the visitor (2 January 2027, Abdou asked for it)

No website goes out before `python3 tools/safe/lock.py` has run and `python3 tools/safe/attack.py sites <id>` says ok. The rules while writing, and those for a client website with accounts, a database or uploads, are in `tools/safe/README.md`. In one line: what a visitor typed, what the browser kept and what stands in the address is written with `textContent` and checked first, no secret is ever in this public repository, and the page loads code only from itself and the fixed three.js. `lock.py` goes over all pages at once: if it writes a website of another task too, that is right and wanted.

State on 2 January 2027: 15 websites and the front page attacked (typed code, changed memory, strange addresses) and repaired, Mozilla HTTP Observatory from C (50) to A+ (135), Sucuri and Google Safe Browsing clean. Look again there once a month.

## Every piece has to bring clients (added on 28 December 2026 at 18:20, Abdou asked for it)

He sent a picture of a post by an Algerian agency that explains why a client does not buy, and asked that all videos be built on it from now on. In our own words, a piece has to answer eight questions. This section comes before the older text here and in the tasks when they differ. Never copy that post, its list or its layout.

| The client | What we do about it, in every number |
|---|---|
| does not see us | First line of the caption in the words that people type: "website for a bakery", "3D website". The story of the day points to the Reel of the day. |
| does not stop | First frame in the middle of the action, first line of 7 words at most, about the viewer's own problem or wish, not about our technique. |
| does not know us from the others | Three things stay the same in every piece: "Website N of 100" on top with the small AR mark beside it (`tools/film/ar-logo-white.svg` or `-blue.svg`), the keyword in a yellow pill (`#ffd45c`, dark letters), and the sentence of the offer. Everything else changes. |
| does not like it | The rules of taste: real photo or realistic 3D, one thing huge, finished. |
| does not listen | The second post of every number speaks to the OWNER of such a shop: one thing that sends his customers away, and the repair, shown with the website of that number. The picture or movement of the table stays, the line changes: see the list below. |
| does not understand what we sell | Every caption ends with the same offer, word for word: "Want one for your shop? I build websites in three languages, with orders on WhatsApp, made for the phone. Send me a message with what you sell." **Never the price of our websites** (Abdou, 28 December 2026, 19:12): not in a picture, a video, a caption, a comment, a story, the bio or the portfolio page, and no "from", "starting at" or "cheap". He agrees on it with each client in private messages. When somebody asks the price in a comment, the reply invites him to write in private. No promised results. Prices of the products inside a demo shop stay. |
| does not trust | No invented reviews, clients or numbers, ever. Until the first real client the proof is the website itself: "try it, it works". When a real client is happy, Abdou asks for one sentence and it goes out with the name only if the client agrees. |
| does not come back | Abdou answers every comment and message on the same day: always give him the reply ready to copy, with one question about THEIR business. A vote or a question gets its answer in the story of the next day. |

### Every Reel keeps a secret (28 December 2026, 19:19, Abdou asked for it)

In his words: the viewer has to stay, feel a surprise, always have something he does not know yet, so that he watches to the end, then watches other Reels and follows. This holds for every Reel, the website Reel and the second post. When it differs from "The five forms" below, this section wins; the forms stay as the way it is filmed.

1. **A question in the first picture.** Something is seen that cannot be named yet: too close, too dark, half covered, or doing something odd. At most five words with it ("Don't open it yet."). The website, the shop and the product are not named.
2. **A new clue every two seconds at most.** Every clue is true, and together they lead to a wrong guess ("covered in gold", "twelve inside", "they won't last the night": everybody thinks of jewels).
3. **Never a second without an open question.** Before building, write the loops down: what opens, at which second, at which second it closes. If a stretch has none, shorten it.
4. **Silence, then the surprise.** 0.1 to 0.2 s of nothing just before it, and the surprise at 55 to 65 percent of the length. Light, colour, sound and speed all change on that beat.
5. **A second surprise: we were inside a website.** The camera leaves the page through the glass of the phone or the laptop (or goes in through it), and the real page is there with its price and its button. Film the scene with the website's own 3D and end on the website's own camera, so that it is true.
6. **The door to the next one.** The last 1.5 s give one true clue about the next number, with "Follow for tomorrow" in the yellow pill. Take it from the table below, and keep the promise in that number.
7. **The end runs into the beginning**, so that the second viewing starts by itself.
8. **Fair play.** The answer to the first question is always in the same Reel. No "part 2 for the answer", no false clue, no invented number. The cover and the first line of the caption do not give the answer away; the caption asks "What did you think it was?".

Length up to 16 s when every second has its question, otherwise 10 to 14 s. The example is `tools/film/secret/` (box of number 5).

| N | First picture, and the words | The surprise | Clue for the next number |
|---|---|---|---|
| 6 | A black edge turns in the dark, heavy metal sound. "Can you lift this?" | It is lifted by one finger: the plate is on a phone. Must show a 20 kg plate, the Reel of 28 December promised it | Number 7 has no smell. Yet. |
| 7 | A golden moon behind violet clouds. "You can't smell this." (made) | The moon is a ball of perfume; the pump is pressed and the fog writes the name of the scent | Number 8 is filthy. |
| 8 | Brown dunes, a finger that nobody sees draws a line. "What's under the dust?" (made) | One wipe, and a headlight looks at you: "Good morning." | Number 9 gets up at four. |
| 9 | Cracked ground that glows from below, crackling. "Where is this?" | It is the crust of a loaf | Number 10 never stands still. |
| 10 | A circle of light, too fast to see. "Guess before it stops." | It slows down: a wheel | Number 11 knows what time it is. |
| 11 | A city of brass, something ticks. "Something is alive in here." | We leave it through the glass of a watch | Number 12 falls from the sky. |
| 12 | A round shadow grows on a plate. "Something is falling." | Six layers land one after the other | Number 13: take a seat. |
| 13 | Chrome and leather turn in the dark, like a cockpit. "Take a seat." | The light goes on: a barber's chair | Number 14 breaks. |
| 14 | Dark hills in rows, a crack runs through. "Don't touch it." | A bar of chocolate, and it snaps | Number 15 puts you to sleep. |
| 15 | White hills under the moon, one of them breathes. "Where is this?" | It is a mattress, somebody sits down | Number 16 has no neighbours. |
| 16 | Black, one small window is lit. "Who lives here?" | The stars come out, then the whole house | Number 17 is one drop. |
| 17 | A green lamp hangs in the dark and grows. "Wait for it." | It falls: a drop of oil | Number 18 is broken. |
| 18 | A dead phone rings. "Somebody is calling." | It opens, and the broken part still glows | Number 19 is rolled up. |
| 19 | A long roll tied with a string. "What's rolled up in here?" | It unrolls through a real living room | Number 20 is already on its way. |
| 20 | A parcel without a name moves by itself. "Is it for you?" | It stops at the door on the map, under your finger | |
| 21 and on | Look for the picture that is taken for something else | | |

### First show how the real thing works, then fall into the website (29 December 2026, 17:23, Abdou asked for it)

In his words: like the video of the key and the lock (`tools/film/lock/`, he likes it). The beginning shows the inside of a real thing, alive and moving, it explains something to people and so they stop, and then it sticks to the website that we built, without a break. This is how the website Reel opens from now on. It joins the secret, it does not replace it: the mechanism in the dark is the first picture, "how does this work?" is the open question, the website is the surprise.

1. **The inside of the real object, cut open, moving from frame 0.** Realistic 3D with real materials and real sounds, never a drawing, never a diagram with arrows. The camera is close.
2. **One idea, and it is true.** Everybody uses the thing, almost nobody knows this. Look the mechanism up before building it; an engineer must find nothing wrong. No number that has not been checked.
3. **Few words.** First line of at most 7 words, a question or half a sentence ("What happens when you press this?"). Then two to four short lines, each one at the moment when the thing it names moves. Without the words the picture must still explain it.
4. **The explanation has steps that wait for each other** (the pins of the lock rise one after the other), so nobody leaves before the last one. 6 to 9 seconds.
5. **The join.** The last movement of the explanation is the first movement of the website: same object, same light, same colour, same direction, same speed. No cut that can be seen, no "and now the website". If the picture could be followed by any other website, the join is wrong.
6. **Then the page is used** for 4 to 6 seconds (the movement of the table, a price, the button), the camera leaves through the glass, the clue for the next number, and the end runs into the beginning.
7. The caption explains the mechanism once more in two or three plain sentences: people save what they learn from.

The example is number 7, `tools/film/pump/`.

| N | What is explained, from the inside | How it turns into the website |
|---|---|---|
| 9 | Dough from the inside: the yeast breathes, bubbles grow, the walls between them stretch, the heat makes them firm. That is where the holes come from. | We are in one of the holes. A knife goes past, light comes in: it is the slice of the website, with the menu on it. |
| 10 | The hub of the back wheel: small spring teeth hold in one direction and jump over the ring in the other. That is the clicking when you stop pedalling. | The ring turns faster, the spokes grow out of it: it is the wheel on the page, and your finger spins it. |
| 11 | The escapement: the spring wants to run away, a small anchor lets one tooth pass, then the next. That is the tick. | The camera rises through the wheels and the glass, the hands go to the real time of the visitor. |
| 12 | The hot plate: the water leaves the surface with a hiss, only then it turns brown and gets its taste. The cheese melts from the edge. | The patty flies up from the plate and lands as the first layer of the stack on the page. |
| 13 | The foot of a barber's chair: the pedal pushes a little oil through a valve under a wide piston, and the oil cannot go back. A small foot lifts a man. | The last push lifts the chair into the light of the page, and it goes on turning under the finger. |
| 14 | Good chocolate snaps because the crystals of the cocoa butter stand close together; melted and cooled badly it only bends. | The crack runs through the crystals, the camera flies back: it is the bar on the page, broken where it was tapped. |
| 15 | Springs in small bags: each one works alone, only those under the body go down. | The same springs go down under the finger, the cloth closes over them: the mattress of the page. |
| 16 | A thick wall of earth: the heat of the day walks through it slowly and arrives inside when the night is already cold. | We follow the warmth out through the wall: outside it is night, the scroll of the page has turned the day. |
| 17 | The drum of an olive mill: it spins, the water is heavier and goes outwards, the oil stays in the middle. | A thread of oil leaves the drum, it is the drop that falls into the bottle on the page. |
| 18 | Under the glass of a phone lies a fine net of wires with a little charge; the finger takes some of it away, and the phone knows where. | The finger touches the net at the broken part: it is the tap on the page, and the part comes out. |
| 19 | One knot: the wool goes round two threads, is pulled down and cut. Then the next one. | The camera goes back, the knots become points, the points a pattern, and the carpet of the page unrolls. |
| 20 | How a parcel is found: signals from satellites arrive at slightly different times, every one gives a circle, and they meet in one point. | The point is the door on the map of the page, and the van is already on its way. |
| 21 and on | Ask: what does everybody use here and nobody has seen from the inside? | |

### So that every Reel goes up, and people follow (29 December 2026, 17:24, Abdou asked for it)

He sees some videos go up and others stay low, wants all of them up, and more followers. What the likes of 29 December say (18 posts, a small account, hints and no proof; views since the 27th cannot be seen from here): the two Reels that show the inside of a thing on one subject had 17 (lock) and 16 (sneaker parts), the headphones 12, the website Reels about 9; the same owner film in two languages 16 minutes apart had 6 and 6; the more posts on one day, the fewer likes for each.

1. A real mechanism that turns into the website (section above) is the first choice for the website Reel.
2. Movement and the question in the first second. 12 s, longer only if every second has its question.
3. Never the same film twice, also not in another language. The second piece shows something else.
4. One fact in every Reel that somebody wants to send to a friend ("did you know how this works?"). Instagram counts sends, watching to the end and likes.
5. No border, no watermark, no silence, no picture that is mostly text, always 1080x1920.
6. At least three hours between two Reels of one day.
7. On Sunday compare views, watch time and sends (Abdou sends pictures of the Insights), not likes, and change the plan by them.
8. No bought followers, no follow for follow, no mass messages.

Open, only Abdou decides: fewer Reels a day (three in place of up to six, the rest as stories and pictures).

### The language of the owner pieces (28 December 2026, 18:43)

Asked whether these videos should be in English or in Darija, Abdou answered Darija. So, from number 6 on:

- **Second post of every number: Darija in Arabic letters**, on the picture and in the caption. Short words that people say in a shop, no school Arabic, no French words when Darija has its own. Last line of the caption: one short sentence in English, so the page stays readable for foreign clients.
- **First post (website Reel) and story: English**, as before. The website keeps its three languages.
- The offer in Darija, word for word, at the end of every owner caption: "تحب واحد كيما هذا لحانوتك؟ نخدم مواقع بثلاث لغات، الطلب يجيك في واتساب، ومخدومة للتليفون. ابعث لي رسالة وقول لي واش تبيع."
- No keyword in Latin letters on these pieces: the yellow pill says "ابعث لي رسالة" and the line after it "وقول لي واش تبيع".
- Set it right to left: `direction:rtl`, text on the right, price and button change sides, bubbles come from the left. Numbers stay left to right (`direction:ltr; unicode-bidi:isolate`). Never put letter spacing on Arabic, it breaks the joined letters. Line height at least 1.2, and room above and below in masks, or the dots are cut.
- Working example: `tools/film/owner/shop.html` run as `shop-ar.html` (the same page, the name switches the language), typeface Alexandria in `tools/film/owner/site/fonts/`. Another Arabic typeface for each number is welcome (Rakkas, Lalezar, Cairo, Changa, El Messiri are free).
- Look at every still in Arabic at full size before publishing: joined letters, dots, question mark ؟ on the left, full stop on the left.

Lines for the owner, for the second post (on the piece from the first frame; a better one is welcome, never the same idea twice). The Darija line is the one that is published, the English one explains it:

| N | Published line (Darija) | In English | What is shown |
|---|---|---|---|
| 6 | قاعتك معمرة حديد، وصفحتك فارغة | Your gym is full of iron. Your page is empty. | Every plate that goes on the bar puts one thing on the page: hours, coach, plan, button |
| 7 | تبيع ريحة، وصورتك توري غير علبة | You sell a smell. Your photo shows a box. | The mist, the light and the colour in place of the box |
| 8 | حتى واحد ما يقرا «أحسن جودة»، وري واش كان قبل | Nobody reads "best quality". Show the before. | Half dirty, half clean, one wipe |
| 9 | خبزك يخرج على 7، شكون يعرف؟ | Your bread is ready at 7. Who knows? | The oven, the hour and the button to keep a loaf |
| 11 | يشوفو 3 ثواني، عطيهم حاجة يلمسوها | They look for three seconds. Give them something to touch. | The gears turn under the finger |
| 12 | 40 حاجة في المنيو، شمن وحدة هي تاعك؟ | Forty things on the menu. Which one is yours? | One burger, huge, the rest steps back |
| 13 | «راك فارغ على 5؟» عشر مكالمات كل يوم | "Are you free at 5?" Ten calls a day. | The chair turns, the free hours light up |
| 14 | يشروها كادو، سقسيتهم على الاسم؟ | They want it as a gift. Did you ask for the name? | A name breaks into the chocolate |
| 15 | حتى واحد ما يشري ناموسية من تصويرة ناموسية | Nobody buys a mattress from a photo of a mattress. | It opens layer by layer |
| 16 | معمرة في أوت، وفي نوفمبر؟ | Full in August. And in November? | The same room in the other season |
| 17 | من أي دوار؟ في أي شهر؟ من بعد الثمن | Which village? Which month? Then the price. | The label tells it |
| 18 | كل يوم يسقسوك: «تخدم هاد التليفون؟» | Every day they ask: do you fix this phone? | A tap on the part, and the answer is there: the model, the part, how long it takes |
| 19 | ديما يسقسو على القياس، حطو هو الأول | They always ask the size. Put it first. | The carpet with its measures in a room |
| 21 to 98 | Ask: which question does this owner hear ten times a day? Answer it on the page. | | |

No owner line may blame a shop for "price in private" or for not showing a price: we do the same with our own, and somebody would say so.

The first piece of this kind is "Why does nobody buy here?" (28 December, tools/film/owner): a bad page turns into a good one in seven steps, with the same chair and the same price. It exists in English and in Darija. Number 48 (chairs) must use another chair.

## What the three pieces have in common

1. A drinks menu shown on a computer and a phone at the same moment (2,559 likes and 879 comments in six days). 2. A leather jacket shop on a dark laptop in a red room (522 likes and 233 comments in 17 hours). 3. A hoodie shop with a slider, as a carousel with the text behind it (211 comments).
- One product, huge, cut out, in the middle. Its name in giant letters behind it.
- The colour of the whole page changes with the product, and it moves in one gesture.
- Name, price, choices and the order button are on the same screen. Nothing to scroll before the wow.
- One short promise in the first line, and one word to write in the comments. That word is where most of the comments come from.
Use these principles. Never copy their layouts, texts, names or pictures.

## How ours goes further

- The movement comes from the subject and exists only in that shop. Ice cream melts, a loaf is cut, a carpet unrolls. If the same movement would fit another shop, look for a better one.
- The world around the devices reacts too: in number 1 the wall behind the computer melts together with the site.
- Real photographs cut out well, or realistic 3D. Best source: one stock photo that shows the whole range in the same light (number 1 uses eight scoops and one empty cone from two photos of the same light). Never drawings.
- A finished shop, not one screen: products, prices in dinars, hours, place, WhatsApp order with the order written, English, French and Arabic, phone first.
- Another typeface, palette, layout and first screen every time. Two neighbours on the Instagram grid never have the same main colour.

## The five forms of the website Reel

| Form | What it is | Tool |
|---|---|---|
| Twin | Computer and phone show the same actions at the same second, on a wall that reacts to them. Line on top, keyword beside the phone. | `tools/film/twin/` (made for number 1, renders in 3 minutes) |
| Dark laptop | One shot, the realistic laptop in a dark room, and the room takes the colour of the product. Opens or moves slowly. | `tools/film/laptop/` |
| Out of the screen | The product leaves the phone or the laptop in 3D and comes back. | `tools/film/examples/phone.*` and `studio.js` |
| Builds itself | An empty page. Every beat adds one thing (colour, name, product, price, button) until the shop is open, then it is used. | `twin` with one device |
| Phone close | The phone fills the frame, a touch point plays with one detail, sounds of the material. | `twin` with the phone alone |

All forms: 1080x1920, 10 to 14 seconds, first frame in the middle of the strongest moment, last frame runs into the first, "Website N of 100" above the line, the keyword on screen, movement on the beat, real sounds of the object under the music. Text between 230 px and 1540 px from the top.

## Creative posting

- The count is the story: "Website N of 100" on every Reel, so that people follow to see the next one.
- One keyword for each shop. The caption says: comment the word, or try it at abdenour-ralmia.vercel.app/<id>. Abdou answers the comments himself, so give him the reply ready to copy.
- "What is inside" (numbers 2, 18, 28, 36, 38, 42, 44, 46, 52, 64, 66, 72, 76, 82, 92, 96) is his signature as an electrical engineering student. The parts must be technically correct.
- Every tenth number the second post looks back: 10, 20, 30 and so on, each time in another form. Number 25 and 75 do it as one picture.
- Votes (A or B) are real: read the answer in the numbers of the post, and say in a later story what won.
- Number 99 is chosen by the people. The Reels of 95 to 98 ask "Which shop should be number 99?". Abdou tells which comment won. No names of commenters in the post.
- Number 100 is a street in 3D with a door for each of the shops. Every door opens its website. Keep one clean picture of each shop front (portfolio/thumbs) from the first day.
- On Sunday compare the five forms with the numbers. The form that wins may replace a weaker one in the next ten rows, the one that loses twice is left out.

## The table

| N | Date | Shop | Name | The movement | First line on the Reel | Keyword | Form | Second post | Kind | Colours | Music | State |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-27 | كريمة وڨلاص | Karmousa | تبدل النكهة، والحانوت كامل يذوب للون الجديد | Change the flavour. The whole shop melts. | SCOOP | Twin | وصفة الموقع في 5 صور: الألوان والخط والحركة، باش الناس يحفظوها | Image | وردي، فستقي، برتقالي | house | published 2026-12-27, sites/karmousa. Reel https://www.instagram.com/reel/DhdQqveA3Yz/, carousel and story the same day |
| 2 | 2026-12-27 | وكالة عقارية | Sakna | الدار تتفتح طابق بطابق، والشمس تدور على حساب الساعة | Open the roof before you book the visit. | KEYS | Dark laptop | شنو كاين لداخل: قفل تاع باب، والمفتاح يدور فيه | Reel | رملي، أزرق سماوي | funk | published 2026-12-27, sites/sakna. Reel https://www.instagram.com/reel/DhdXdquqa4S/, story the same day, second Reel (lock) https://www.instagram.com/reel/Dhdekh-TBZm/ |
| 3 | 2026-12-28 | عصير طبيعي | Asra | الفاكهة تتقسم وتتعصر، والكاس يتعمر بقد ما تسكرولي، وكي تطلع تشرب | Scroll to squeeze. | JUICE | Twin | ليكيت القرعة في 3 نكهات، صورة وحدة قوية | Image | برتقالي، أحمر، أخضر | italian (italo) | published 2026-12-28, sites/asra. Reel https://www.instagram.com/reel/Dheymf7yTqm/, story the same day, second post (labels) https://www.instagram.com/p/Dhe5qviik25/ |
| 4 | 2026-12-28 | سبادر | Khatwa | السبادرية تتفكك، وكل قطعة تبدل لونها وحدها | Build the sneaker before you buy it. | KICKS | Out of the screen | السبادرية تطيح من الفوق وتتركب قطعة قطعة على الإيقاع | Reel | أبيض، أزرق كهربائي | lofi | published 2026-12-28, sites/khatwa. Reel https://www.instagram.com/reel/DhfTNPuKiAk/, second Reel https://www.instagram.com/reel/DhfbQRsu4zi/, story the same day |
| 5 | 2026-12-28 | حلويات تقليدية | Sniwa | الصينية تتعمر حبة بحبة، والعلبة تتغلق وحدها | Fill the box. It closes itself. | SWEETS | Dark laptop | زوج علب، A ولا B؟ الناس يختارو | Image | عنابي، ذهبي | oriental | published 2026-12-28, sites/sniwa. Reel https://www.instagram.com/reel/DhfiRoMNMCf/, story the same day, picture https://www.instagram.com/p/Dhfpi_DCM_M/ (chat) |
| 6 | 2026-12-29 | قاعة رياضة | Hdida | كل ديسك تزيدو على الباره يبدل الاشتراك والثمن | Add a plate. Your plan changes. | LIFT | Twin | تليفون بصفحة فارغة تحت باره تاع 170 كيلو، وكل حاجة تتزاد في الصفحة تطلعو درجة حتى يرفدها | Reel | أسود، أصفر | trap | published 2026-12-29, sites/hdida. Reel https://www.instagram.com/reel/DhhtHFvBouZ/, second Reel (Darija) https://www.instagram.com/reel/Dhh0HVbHMRZ/, story the same day |
| 7 | 2026-12-29 | عطور | Layl Abyad | الرذاذ يخرج من القرعة ويكتب اسم الريحة | You can't smell a website. So we did this. | SCENT | Builds itself | بوستر: القرعة تحت شمس العشية وظلها ملون | Image | بنفسجي غامق، عنبر | french | published 2026-12-29, sites/layl-abyad. Reel https://www.instagram.com/reel/DhhWxPTuMPG/, story the same day, second post sent at 07:46 but not confirmed (look at the profile before sending it again) |
| 8 | 2026-12-29 | غسيل السيارات | Lamaa | تمسح الغبرة على الطوموبيل بالمؤشر | Clean the car with your cursor. | SHINE | Dark laptop | قبل وبعد: لافتة قديمة تتبدل بمسحة وحدة | Reel | أزرق، فضي | funk | published 2026-12-29, sites/lamaa. Reel https://www.instagram.com/reel/Dhia88TBjxK/, second Reel https://www.instagram.com/reel/DhiiFhpQ-fb/, story the same day |
| 9 | 2027-01-02 | مخبزة | Tarf | الخبزة تتقطع، وكل شريحة تخبي حاجة من المنيو | Cut the bread. Find the menu. | BREAD | Twin | كيس الخبز بالورق، بتصميم كامل | Image | أحمر آجري، قمحي، واللون يتبدل مع كل خبزة | french | published 2027-01-02, sites/tarf. Reel https://www.instagram.com/reel/DhrsZvXgxfx/, story the same day, second post (bag, two pictures) sent at 08:07 but not confirmed (look at the profile before sending it again) |
| 10 | 2027-01-02 | دراجات | Dawra | العجلة تدور، والكادر والطريق يتبدلو معاها | Spin the wheel. Change the bike. | RIDE | Phone close | 10 من 100: عشر مواقع في ريل واحد، شكون الأحسن؟ | Reel | أخضر، برتقالي فاقع | house | published 2027-01-02, sites/dawra. Reel https://www.instagram.com/reel/DhsCoMCl6o4/, second Reel (ten cards in the spokes, a vote 1 to 10) https://www.instagram.com/reel/DhsXmOgnj6Z/, story the same day |
| 11 | 2027-01-02 | ساعات يد | Dqiqa | الساعة تتفتح والدروج يدورو على وقتك تاع بصح | This watch shows your real time. | TIME | Twin | كيفاه تخدم الساعة، في 5 صور للحفظ | Image | أخضر زمردي، نحاسي | lofi | published 2027-01-02, sites/dqiqa. Reel https://www.instagram.com/reel/Dhssm3gAblG/, story the same day, second post (six pictures) sent at 17:36 but not confirmed (look at the profile before sending it again) |
| 12 | 2027-01-03 | برغر | Tabqa | كل طبقة تطيح فوق ختها وتزيد في الثمن | Drop a layer. Pay for what you stack. | STACK | Dark laptop | البرغر يتبنى في 6 ثواني على الإيقاع | Reel | أحمر، أصفر خردل | funk |  |
| 13 | 2027-01-03 | حلاق رجالي | Mqass | الكرسي يدور، وكل دورة توريك حلاقة وثمنها | Spin the chair. Pick the cut. | CHAIR | Twin | لوحة الأسعار مكتوبة على مرايا | Image | أخضر قرعة، كروم | lofi |  |
| 14 | 2027-01-03 | شوكولاطة | Kakawa | اللوح يتكسر وين تكليكي، والكراميل يسيل | Break it. Go on. | SNAP | Out of the screen | صوت تكسار اللوح من قريب، حلقة ما تحبسش | Reel | بني غامق، وردي | french |  |
| 15 | 2027-01-04 | ناموسيات | Ghafwa | تضغط على الناموسية وتشوف الطبقات كيفاه تهزك | Press the mattress. See how it holds you. | SLEEP | Dark laptop | الناموسية مفتوحة طبقة بطبقة، صورة وحدة | Image | أزرق ليلي، أبيض | lofi |  |
| 16 | 2027-01-04 | دار ضيافة في الصحراء | Erg Blue | السكرول يبدل النهار لليل، والنجوم يطلعو | Scroll until the stars come out. | DUNES | Twin | ماكيت الدار يتضوى غرفة بغرفة | Reel | رملي، كحلي | rai |  |
| 17 | 2027-01-05 | زيت الزيتون | Zebboudja | القطرة تطيح وتعمر القرعة، وكل جني ولونو | Every harvest has its own green. | OLIVE | Builds itself | القرعة وليكيتها على حجر فالشمس | Image | أخضر زيتوني، ليموني | oriental |  |
| 18 | 2027-01-05 | تصليح التليفونات | Sellek | التليفون يتفكك، تكليكي على القطعة المكسورة يطلع الثمن | Tap the broken part. Get the price. | FIX | Dark laptop | شنو كاين لداخل: كاميرا تاع تليفون | Reel | سماوي، أسود | trap |  |
| 19 | 2027-01-06 | زرابي | Khoyout | الزربية تتفرش قدامك في صالون تاع بصح | Unroll it in your living room first. | CARPET | Twin | نفس الزربية في 3 ديار، شكون الأحسن؟ | Image | أحمر رماني، نيلي | rai |  |
| 20 | 2027-01-06 | توصيل | Tariqi | الكاميون يمشي على خريطة 3D حتى لباب الدار | Follow the parcel, not the number. | PARCEL | Phone close | 20 من 100: كل موقع بثانية، على الإيقاع | Reel | أصفر، بنفسجي | funk |  |
| 21 | 2027-01-07 | مجوهرات | Louiza | تحرك الضو، والحجرة ترد عليك | Move the light. The stone answers. | RING | Twin | العلبة تتفتح على ضو واحد، صورة من قريب | Image | كحلي، ذهب وردي | french |  |
| 22 | 2027-01-07 | لباس نادي كرة | FC Rimal | تكتب اسمك ورقمك، والقميص يدور بيهم | Type your name. Wear the shirt. | SHIRT | Dark laptop | القميص يرفرف وألوانو يتبدلو | Reel | أخضر، أبيض، أحمر | trap |  |
| 23 | 2027-01-08 | أتاي | Berrad | البراد يصب من الفوق والكيسان يتعمرو | Pour from higher. That's the rule. | TEA | Twin | علب الأتاي مصففة كيما لوحة ألوان | Image | أخضر نعناعي، نحاسي | oriental |  |
| 24 | 2027-01-08 | كراء السيارات | Kriya | الطوموبيل تتبدل وهي ماشية، والطريق ما تحبسش | Swap the car without stopping. | DRIVE | Out of the screen | الضو يتمشى على الطوموبيل في الظلام | Reel | برتقالي غروب، أسود | house |  |
| 25 | 2027-01-09 | كتب | Waraqa | الحانوت يتفتح كيما كتاب، وكل صفحة رف | Open the shop like a book. | PAGES | Dark laptop | 25 من 100: خمسة وعشرين موقع في صورة وحدة | Image | كريمي، أحمر قاني | french |  |
| 26 | 2027-01-09 | مشاوي | Jamra | الجمر يتشعل وين تقرب المؤشر | Blow on the coals. | GRILL | Twin | جمر من قريب بالصوت، حلقة ما تحبسش | Reel | أسود، برتقالي ناري | rai |  |
| 27 | 2027-01-10 | نباتات الدار | Nebta | النبتة تكبر مع السكرول | Scroll slowly. It's growing. | GREEN | Builds itself | بطاقة سقي لخمس نباتات، للحفظ | Image | أخضر، تراكوتا | lofi |  |
| 28 | 2027-01-10 | لمبات وإنارة | Dwiya | تشعل اللمبة، والغرفة كامل تتبدل | Turn it on. Watch the room change. | LIGHT | Dark laptop | شنو كاين لداخل: لمبة LED | Reel | أصفر دافي، أزرق | house |  |
| 29 | 2027-01-11 | خياطة وبدلات | Khayt | تبدل القماش والبدلة تبقى تتحرك | Change the fabric, not the suit. | FABRIC | Twin | دفتر الأقمشة مفتوح، تصميم كامل | Image | رمادي، نبيتي | italian |  |
| 30 | 2027-01-11 | مطعم حوت | Mersa | الماء يطلع في الشاشة وحوت اليوم يدخل للمنيو | Today's catch swims into the menu. | CATCH | Phone close | 30 من 100: تصفيات، موقع ضد موقع | Reel | تركوازي، مرجاني | rai |  |
| 31 | 2027-01-12 | طبيب أسنان | Dhahka | تورّي السنة، والموقع يشرحلك المواعيد | Point at the tooth. Book the right visit. | SMILE | Twin | زر الحجز: غلطة وحدة تتصلح، قبل وبعد | Image | أبيض، نعناعي | house |  |
| 32 | 2027-01-12 | ألعاب خشب | Khachba | المكعبات يطيحو وتبني بيهم اسمك | Write your name in wooden blocks. | BLOCKS | Dark laptop | مكعبات يطيحو ويتركبو وحدهم | Reel | أحمر، أصفر، أزرق | funk |  |
| 33 | 2027-01-13 | عسل | Chahda | العسل يسيل من الفوق ويعمر الحروف | Watch the name fill with honey. | HONEY | Twin | قرعة العسل بليكيت، والضو يعدي منها | Image | عنبري، أسود | oriental |  |
| 34 | 2027-01-13 | مسبح | Ghatsa | المؤشر يدير موجات، والأسعار تحت الماء | Touch the water. | DIVE | Out of the screen | الضو يرقص على قاع المسبح، حلقة | Reel | تركوازي، أصفر | house |  |
| 35 | 2027-01-14 | مصور أعراس | Lamha | الصور يطيحو ويتحمضو قدامك | The photo develops while you wait. | PHOTO | Dark laptop | ألبوم مفتوح، غلاف وصفحات | Image | أسود، وردي فاتح | french |  |
| 36 | 2027-01-14 | موتوات | Barq Moto | الموتور يتفتح والبيسطون يخدم مع الصوت | Open the engine. Hear it run. | ENGINE | Twin | شنو كاين لداخل: بيسطون يخدم بالبطيء | Reel | أحمر، كروم | trap |  |
| 37 | 2027-01-15 | ڨاطو الأعراس | Tabaqat | تزيد طابق، وتختار الزواق | Add a floor to the cake. | CAKE | Builds itself | ڨاطو أبيض ولا ملون؟ الناس يختارو | Image | أبيض، وردي، ذهبي | french |  |
| 38 | 2027-01-15 | مكبرات الصوت | Sada | تعلي الصوت والصفحة كامل تتحرك | Turn it up. The page moves. | BASS | Dark laptop | شنو كاين لداخل: سبيكر، والممبران يضرب | Reel | أسود، بنفسجي نيون | house |  |
| 39 | 2027-01-16 | كوزينات | Kousina | تبدل الخشب والرخام والأبواب يتفتحو | Try the kitchen before the carpenter comes. | KITCHEN | Twin | كوزينة وحدة بثلث ألوان | Image | أخضر غامق، رخام | italian |  |
| 40 | 2027-01-16 | وكالة سفر | Jnah | تحل ستار الطيارة وتشوف وين رايح | Lift the blind. Choose the city. | WINDOW | Phone close | 40 من 100: طيارة تعدي على أربعين موقع | Reel | سماوي، برتقالي | funk |  |
| 41 | 2027-01-17 | قهوة باردة | Thalja | الثلج يطيح في الكاس والحليب يتخلط | Drop the ice. Watch it swirl. | ICED | Twin | المنيو محطوط على طاولة، تصميم كامل | Image | بني، أزرق فاتح | lofi |  |
| 42 | 2027-01-17 | كاميرات | Adassa | كل صفحة تتحل كيما فتحة العدسة | Every page opens like a lens. | LENS | Dark laptop | شنو كاين لداخل: عدسة تاع كاميرا | Reel | أسود، أحمر | trap |  |
| 43 | 2027-01-18 | لباس الذراري | Boutchou | الحوايج على حبل، والريح يحركهم، تجبد وحدة | Pull it off the line. | PEGS | Twin | بطاقة القياسات، بسيطة وللحفظ | Image | سماوي، أصفر، وردي | funk |  |
| 44 | 2027-01-18 | كهربائي ديار | Tayar | دار مقطوعة، تكليكي على الغرفة اللي فيها المشكل | Click the room with the problem. | SPARK | Out of the screen | شنو كاين لداخل: ديجونكتور | Reel | أصفر، كحلي | trap |  |
| 45 | 2027-01-19 | توابل | Attar | تخلط التوابل بالغرام واللون يتبدل | Mix your own. Grams and all. | SPICE | Dark laptop | التوابل من الفوق، كيما لوحة ألوان | Image | كركمي، أحمر، بني | oriental |  |
| 46 | 2027-01-19 | طاقة شمسية | Chams Dar | تحرك الشمس والعداد يحسب | Move the sun. Read the meter. | SOLAR | Twin | شنو كاين لداخل: لوحة شمسية طبقة بطبقة | Reel | أزرق، أصفر شمس | house |  |
| 47 | 2027-01-20 | مكياج | Kohla | اللون يتمسح على الشاشة كيما الروج | Swipe the colour. Literally. | SWATCH | Builds itself | مسحات روج حقيقية، صورة قوية | Image | فوشيا، أحمر، كحلي | french |  |
| 48 | 2027-01-20 | كراسي وأثاث | Korsi | تفك الكرسي وتعاود تركبو على ذوقك | Take the chair apart. Rebuild it your way. | SEAT | Dark laptop | كرسي يتركب وحدو في لقطة وحدة | Reel | برتقالي محروق، خشب | lofi |  |
| 49 | 2027-01-21 | مدرسة لغات | Kelma | تقرب من الكلمة تتبدل لغتها | Touch a word. It changes language. | WORDS | Twin | كلمات من 3 لغات في بوستر واحد | Image | أصفر، أزرق، أحمر | french |  |
| 50 | 2027-01-21 | مهندس معماري | Mimar | الماكيت يتبنى طابق بطابق مع السكرول | Scroll and it builds itself. | BUILD | Phone close | 50 من 100: نص الطريق، جدار فيه 50 موقع | Reel | إسمنتي، أحمر | lofi |  |
| 51 | 2027-01-22 | خضرة للدار | Haoucha | تعمر الصندوق، ويجيك نهار الجمعة | Pack the crate. We bring it Friday. | CRATE | Twin | الصندوق من الفوق، مرتب بالألوان | Image | أخضر، بنفسجي باذنجاني | rai |  |
| 52 | 2027-01-22 | طائرات درون | Tayara | الدرون يطير مع المؤشر داخل الحانوت | Fly the drone through the shop. | DRONE | Dark laptop | شنو كاين لداخل: موتور تاع درون | Reel | رمادي، أخضر فسفوري | trap |  |
| 53 | 2027-01-23 | فخار | Qolla | الطين يدور وتشكلو بالمؤشر | Shape the bowl with your mouse. | CLAY | Twin | طبسي فخار وظلو، بوستر ساكت | Image | تراكوتا، أزرق باهت | oriental |  |
| 54 | 2027-01-23 | نادي ملاكمة | Dharba | كل ضربة على الكيس توريك حصة | Hit the bag. Book the round. | PUNCH | Out of the screen | الكيس يتهز على الإيقاع، حلقة | Reel | أحمر دموي، أسود | trap |  |
| 55 | 2027-01-24 | ستائر | Sitar | تجبد الستار والضو يدخل للبيت | Pull the curtain. | CURTAIN | Dark laptop | القماش من قريب، 4 ألوان | Image | كتاني، أصفر شمس | french |  |
| 56 | 2027-01-24 | ڨازوز | Gazouz | تخض القرعة والفقاقيع تعمر الشاشة | Shake it. We dare you. | FIZZ | Twin | الكانات يدورو والماء يترش عليهم | Reel | أحمر، أخضر ليموني، برتقالي | funk |  |
| 57 | 2027-01-25 | لوازم القطط | Qattous | ترمي كرة الصوف وهي تحل الرفوف | Throw the ball. The shop opens. | PAWS | Builds itself | كيس الماكلة بتصميم كامل | Image | برتقالي، بنفسجي فاتح | lofi |  |
| 58 | 2027-01-25 | صباغة الديار | Sebbagh | تصبغ الحيط وتشوف اللون في ضو النهار والليل | Paint the wall before you buy the tin. | PAINT | Dark laptop | الصباغة تسيل من الفوق، حلقة | Reel | كل نهار لون | house |  |
| 59 | 2027-01-26 | نجار | Louh | تقطع اللوح بالقياس تاعك والثمن يتبدل | Cut it to your size. | WOOD | Twin | أنواع الخشب بالاسم، للحفظ | Image | خشبي، أخضر | italian |  |
| 60 | 2027-01-26 | سينما | Chacha | الضو يطفى، وتختار الكرسي في القاعة | The lights go down. Choose your seat. | CINEMA | Phone close | 60 من 100: إعلان فيلم للمواقع | Reel | أحمر مخملي، أسود | house |  |
| 61 | 2027-01-27 | مطعم كسكسي | Gasaa | الڨصعة تدور وتطلب واش راك تشوف | Turn the plate. Order what you see. | PLATE | Twin | منيو مطوي على طاولة | Image | أصفر، تراكوتا | rai |  |
| 62 | 2027-01-27 | تخييم | Kheyma | الخيمة تتركب بسكرول والليل ينزل | Pitch the tent with one scroll. | CAMP | Dark laptop | الخيمة تتضوى من الداخل فالليل | Reel | أخضر غابة، برتقالي | lofi |  |
| 63 | 2027-01-28 | حرير وشالات | Harir | المؤشر هو الريح، والقماش يطير | You are the wind. Move. | SILK | Twin | ألوان الحرير، صورة من قريب | Image | زمردي، فوشيا | oriental |  |
| 64 | 2027-01-28 | آلات موسيقية | Watar | تضرب الأوتار وتسمعهم بصح | Play the shop. | STRINGS | Out of the screen | شنو كاين لداخل: عود، ومنين يخرج الصوت | Reel | خشبي، أحمر غامق | rai |  |
| 65 | 2027-01-29 | صابون تقليدي | Raghwa | تحك الصابونة وهي ترغي | Rub the soap. It foams. | SOAP | Dark laptop | تغليف بالورق، تصميم كامل | Image | زيتوني، أبيض | french |  |
| 66 | 2027-01-29 | روبوتيك | Robotna | ذراع روبوت يمدلك الكاتالوڨ | The robot hands you the menu. | ROBOT | Twin | شنو كاين لداخل: سيرفو موتور | Reel | أبيض، برتقالي | trap |  |
| 67 | 2027-01-30 | جبن | Jbina | تقطع قطعة والميزان يحسب الثمن | Cut a slice. The scale does the maths. | CHEESE | Builds itself | لوح الجبن من الفوق | Image | أصفر، أزرق | italian |  |
| 68 | 2027-01-30 | صبابط كلاسيك | Sabbat | تلمع الصباط حتى يبان فيه الحانوت | Polish it until you see the shop. | POLISH | Dark laptop | قبل وبعد: صباط قديم يرجع جديد | Reel | بني كونياك، أخضر غامق | funk |  |
| 69 | 2027-01-31 | مكتب محامي | Haqq | تحط سؤالك على الميزان وتاخذ موعد | Put your question on the scale. | SCALE | Twin | بطاقة أعمال على رخام | Image | كحلي، نحاسي | lofi |  |
| 70 | 2027-01-31 | كيران وسفر | Mahatta | لوحة المواعيد تتقلب كيما المحطات القديمة | The board flips. Your seat is booked. | BOARD | Phone close | 70 من 100: لوحة تقلب أسماء المواقع | Reel | أسود، أصفر | funk |  |
| 71 | 2027-02-01 | صالة ألعاب | Lobby 31 | كل زر في الكيبورد يحجزلك بلاصة | Press a key. Take a seat. | PLAY | Twin | الأسعار مكتوبة على زرار الكيبورد | Image | بنفسجي نيون، سماوي | trap |  |
| 72 | 2027-02-01 | شحن السيارات الكهربائية | Chahna | الكابل يتبع المؤشر ويتبرونشى | Plug in the page. | PLUG | Dark laptop | شنو كاين لداخل: شارجور | Reel | أخضر كهربائي، أبيض | house |  |
| 73 | 2027-02-02 | روضة أطفال | Fracha | ورقة تتطوى وتولي فراشة | Fold the paper. Meet the school. | FOLD | Twin | برنامج السمانة، ورقة مطوية | Image | أصفر، وردي، سماوي | funk |  |
| 74 | 2027-02-02 | فريب | Bala | تسرح العلاقة من بيسة لبيسة | One of each. Slide the rack. | VINTAGE | Out of the screen | العلاقة تدور على الإيقاع | Reel | جينز، أحمر | house |  |
| 75 | 2027-02-03 | مطبعة | Tabaa | الصفحة تتطبع لون بلون | Print the page, one colour at a time. | PRINT | Dark laptop | 75 من 100: 75 بطاقة في صورة وحدة | Image | سماوي، ماجنتا، أصفر | italian |  |
| 76 | 2027-02-03 | كليماتيزور | Barda | تنقص الحرارة والشاشة تتجمد | Turn it down. The page freezes. | COLD | Twin | شنو كاين لداخل: كليماتيزور، والغاز يدور | Reel | أزرق جليدي، أبيض | trap |  |
| 77 | 2027-02-04 | نحاس | Nhass | تقرب الضو والنقش يبان | Bring the lamp closer. | COPPER | Builds itself | صينية نحاس، صورة من الفوق | Image | نحاسي، أخضر غامق | oriental |  |
| 78 | 2027-02-04 | تنس وبادل | Volley 46 | الكرة تضرب في الأزرار وتحل الصفحات | Serve. The page answers. | SERVE | Dark laptop | الكرة تنقز على الإيقاع، حلقة | Reel | أصفر كرة، أزرق | funk |  |
| 79 | 2027-02-05 | تمور | Arjoun | تهز العرجون والتمر يطيح في العلبة | Shake the branch. | DATES | Twin | علبة التمر مفتوحة، تصميم كامل | Image | بني عسلي، أخضر نخيل | rai |  |
| 80 | 2027-02-05 | ستوديو بودكاست | Mikro | تهدر والموجة تتحرك بصوتك | Say something. The site listens. | MIC | Phone close | 80 من 100: كل موقع بصوتو | Reel | أحمر، رمادي | lofi |  |
| 81 | 2027-02-06 | قرطاسية | Stilo | الستيلو يكتب طلبك بخط اليد | The pen writes your order. | INK | Twin | الأدوات مرتبة من الفوق بالألوان | Image | أزرق حبر، أصفر | french |  |
| 82 | 2027-02-06 | مصنع موتورات | Moharik | الموتور يتفتح والحقل المغناطيسي يبان يدور | Open the motor. Follow the field. | MOTOR | Dark laptop | شنو كاين لداخل: موتور كهربائي كامل | Reel | نحاسي، أزرق | trap |  |
| 83 | 2027-02-07 | ماكارون | Loza | تبني برج وما تخليهش يطيح | Stack them. Don't let it fall. | MACARON | Twin | زوج علب، A ولا B؟ | Image | وردي، فستقي، ليلكي | french |  |
| 84 | 2027-02-07 | كارتينڨ | Virage | تدير دورة بالسكرول والوقت يتحسب | Scroll a lap. Beat the time. | LAP | Out of the screen | خوذة تتبدل ألوانها في الدوران | Reel | أحمر، أبيض، أسود | funk |  |
| 85 | 2027-02-08 | معرض فني | Riwaq 9 | تمشي في رواق وتقرب للأعمال | Walk in. Get as close as you like. | GALLERY | Dark laptop | بوستر المعرض معلق في الزنقة | Image | أبيض، أزرق كلاين | lofi |  |
| 86 | 2027-02-08 | لوازم الكوزينة | Miqla | تقلب المقلة والوصفة تتقلب معاها | Flip it. | FLIP | Twin | بان كيك ينقلب في الهوا، حلقة | Reel | أحمر، كروم | italian |  |
| 87 | 2027-02-09 | زريعة وفلاحة | Zriaa | تزرع حبة وتشوف الموسم في سكرول واحد | One seed. One scroll. One season. | SEED | Builds itself | أكياس الزريعة، 4 تصاميم مع بعض | Image | أخضر، بني ترابي | rai |  |
| 88 | 2027-02-09 | مسرح وتذاكر | Rideau | الستار يتحل والتذكرة تتقطع في يدك | Tear your ticket. | TICKET | Dark laptop | التذكرة تتقطع بالصوت، من قريب | Reel | أحمر، ذهبي | french |  |
| 89 | 2027-02-10 | أوتيل | Satah | تضغط على الطابق والمصعد يطلع بيك | Press a floor. | FLOOR | Twin | مفتاح الغرفة وبطاقتو | Image | أخضر زجاجي، نحاسي | house |  |
| 90 | 2027-02-10 | أغلفة التليفون | Ghlaf | التليفون يطيح وينقز بلا ما ينكسر | Drop it. It bounces. | CASE | Phone close | 90 من 100: عشرة باقيين، الناس يتوقعو | Reel | ليلكي، برتقالي | trap |  |
| 91 | 2027-02-11 | كوسميتيك طبيعي | Qatra | قطرة تتكبر وتشوف واش فيها | Look inside one drop. | DROP | Twin | ورقة المكونات، واضحة وللحفظ | Image | أخضر فاتح، كهرماني | french |  |
| 92 | 2027-02-11 | غسيل الحوايج | Sabbana | الطنبور يدور والحوايج يخرجو نقيين | Start the machine. | WASH | Dark laptop | شنو كاين لداخل: ماكينة غسيل | Reel | أزرق، أبيض، أصفر | funk |  |
| 93 | 2027-02-12 | ورق الجدران | Hayt | ترول الورق على الحيط من الفوق للتحت | Roll it down the wall. | ROLL | Twin | نفس البيت بأربع أوراق | Image | أخضر، وردي، كحلي | italian |  |
| 94 | 2027-02-12 | كراء القفاطن | Fostan | القفطان يدور والطرز يلمع | Turn once. See every stitch. | DRESS | Out of the screen | القماش يطيح بالبطيء، من قريب | Reel | زمردي، ذهبي | oriental |  |
| 95 | 2027-02-13 | حليب وياغورت | Hlib | الحليب يترش وياخذ شكل كل حاجة | Pour it. It becomes the menu. | MILK | Dark laptop | قرع زجاج مصففين، صورة وحدة | Image | أبيض، أزرق، توت | italian |  |
| 96 | 2027-02-13 | تعليم السياقة | Dirksyon | تدور الفولان والطريق يدور معاك | Take the wheel for ten seconds. | WHEEL | Twin | شنو كاين لداخل: الديريكسيون كيفاه تدور الروايد | Reel | أحمر، أبيض | rai |  |
| 97 | 2027-02-14 | مكسرات | Qerqaa | المكسرات يطيحو في الكيس وتحبسهم بالغرام | Stop it at 500 grams. | NUTS | Builds itself | الكيس بتصميم كامل | Image | بني، أخضر فستقي | oriental |  |
| 98 | 2027-02-14 | محافظ جلد | Jeld | الخيط يمشي على الجلد ويكتب حروفك | Stitch your initials. | LEATHER | Dark laptop | المحفظة تتفتح وتتغلق، حلقة | Reel | كونياك، كريمي | italian |  |
| 99 | 2027-02-15 | الحانوت اللي يختاروه الناس | يختاروه الناس | أكثر تعليق عندو لايكات هو اللي يتخدم | You chose this one. | NEXT | Twin | التعليقات اللي وصلت، والفكرة اللي ربحت، بلا أسماء | Image | على حساب الحانوت | funk |  |
| 100 | 2027-02-15 | الزنقة: المية حانوت | Street 100 | زنقة 3D فيها كامل الحوانيت، وكل باب يدخلك لموقعو | 100 shops that don't exist. One street. | STREET | Phone close | 100 من 100: نمشيو في الزنقة من الباب الأول للأخير | Reel | كامل الألوان | house |  |
