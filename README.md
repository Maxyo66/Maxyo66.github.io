# Maxyo66 portfolio

Live at https://maxyo66.github.io

`index.html` is built from the design source `tools/Main.dc.html` (the same file the Claude version of the portfolio runs) with `tools/build.js`:

From the top folder of a fresh clone:

```
npm i --prefix tools preact@10.29.8 htmlparser2@12.0.0
node tools/build.js tools/Main.dc.html . tools/assets.json
python3 tools/check.py
python3 tools/voice-check.py
```

Those two versions reproduce the published `index.html` byte for byte. `check.py` catches the slips that have happened before: a forgotten rebuild, a price that differs between pages, a broken link, a missing link preview.

Images, video and sound live in `assets/`. Music and chimes by a friend of Max's.
