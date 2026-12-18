# The web page of the guide

`public/` is the page that is published at https://manuellujanvilchez.onrender.com/fabric-starter/. It is made from `guide/en.md`, `guide/es.md` and the pictures of `images/`:

```powershell
python images/draw.py
pip install markdown
python site/build.py
```

The cover for social networks, `public/art/cover-<lang>.png`, is made by hand from `images/cover-<lang>.svg`, with a browser that can read local files:

```powershell
msedge --headless=new --allow-file-access-from-files --window-size=1200,630 --screenshot=cover-en.png images/cover-en.svg
```

The pixel art and the pixel font in `public/` come from the author's website, and the MIT license does not cover them.
