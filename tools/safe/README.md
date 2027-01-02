# Safe websites

Abdou asked for this on 2 January 2027. Before every push of a website:

1. `python3 tools/safe/lock.py` writes two things into every page: the line that tells the browser which code, pictures and addresses the page may use (Content-Security-Policy), and the fingerprints of three.js, so that the browser refuses the file if somebody changes it on the other server. Run it again after every change of the import map or of a `<script>` inside the page: with an old fingerprint the browser refuses the script and the page stays empty. `--check` only looks.
2. `python3 tools/safe/attack.py sites <id>` plays a bad visitor: code in every text box, in everything the site keeps in the browser, and in the address. `RUN` (code ran) and `BREAK` (the page stopped) must both be zero.
3. `python3 tools/phone/check.py` as before.

The head of every page needs `<meta charset="utf-8">` as its first line: the protection line goes right behind it, before any script.

## Rules while writing

- Words from a visitor, from the browser's memory (`localStorage`), from the address or from a server go on the page with `textContent` (or `value`, `alt`), never with `innerHTML`. `innerHTML` is only for our own fixed texts.
- What comes back from `localStorage` is checked before it is used: known product (`Object.hasOwn(P, id)`, not `P[id]`, because `P["constructor"]` exists too), whole number with a limit, price counted again from our own list.
- The language from the address or from the memory also with `Object.hasOwn(T, lang)`, otherwise "en".
- Text in a WhatsApp link always through `encodeURIComponent`. Links to other addresses with `target="_blank"` also have `rel="noopener"`.
- No `onclick="..."` in the page, no `eval`. Other addresses only three.js 0.170.0 and Google fonts. Something new (a map, a video, a form service) needs its address in `lock.py` first.
- Filming tools that put a script into a page with `add_script_tag` open it with `bypass_csp=True`.
- `vercel.json` adds the rest for the whole address (nosniff, no foreign frames, no camera, microphone or place). The daily tasks leave that file as it is.

## A client website with accounts, a database or uploads

The 100 websites have none of these. For a client who needs them:

- Passwords: best is a ready login service (Supabase Auth). If we keep them ourselves: Argon2id (19 MiB, 2 passes, 1 lane) or bcrypt with cost 12, never plain text, never MD5 or SHA alone. In Postgres `gen_salt('bf')` alone means cost 6, too low: write `gen_salt('bf', 12)`.
- Database: values always as parameters (`WHERE email = ?` with `[email]`), never put together as text. In Supabase, row level security on every table and a rule for each one; an admin function checks the person inside itself.
- Keys: only the public key (`anon` or `publishable`) may be in the page. `service_role`, mail, payment and AI keys stay on the server in its settings, never in the repository. A secret that was ever pushed is changed, not only deleted.
- Prices, roles and limits are checked again on the server. The page can be changed by anybody.
- Uploads: allowed types, size limit, the content is looked at and not only the name, a new name made by us, private folder when it holds papers or faces.
- Limits on tries for login, forms and codes. HTTPS only. A copy of the data once a week.
- After it is online: Mozilla HTTP Observatory, Sucuri SiteCheck, Google Safe Browsing, and for Supabase its own security list.
