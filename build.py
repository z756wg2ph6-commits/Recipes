"""Build one page per recipe from recipes.json. Run: python3 build.py (needs Pillow for the pictures)."""
import html, json, math, pathlib
BASE = "https://z756wg2ph6-commits.github.io/Recipes/"
ROOT = pathlib.Path(__file__).parent
R = json.loads((ROOT / "recipes.json").read_text())
E = lambda s: html.escape(str(s), quote=True)
CSS = """:root{color-scheme:light dark;--f:light-dark(#ffd042,#3a2c05);--b:light-dark(#fff,#17140d);--i:light-dark(#1f1a10,#fbf3df);--l:light-dark(#e9dfc4,#3d3420);--h:light-dark(#c4261a,#ff8a70)}
*{box-sizing:border-box}body{margin:0;background:var(--b);color:var(--i);font:18px/1.5 -apple-system,system-ui,sans-serif}header{background:var(--f)}header>div,main{max-width:1000px;margin:auto;padding:28px 20px}
h1{font-size:clamp(32px,6vw,48px);line-height:1.08;margin:0}h2{font-size:26px;margin:0 0 8px}a{color:inherit}header p{margin:10px 0 0}header>div{display:grid;grid-template-columns:minmax(0,1fr) clamp(96px,24vw,210px);gap:20px;align-items:center}img{width:100%;border-radius:20px;display:block}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:32px 52px}ul{list-style:none;padding:0;margin:0}ul li{padding:10px 0;border-bottom:1px solid var(--l)}ol{padding-left:28px;margin:0}ol li{padding:8px 0 8px 6px}ol li::marker{font-weight:700;color:var(--h)}.tip{background:var(--f);border-radius:14px;padding:14px 16px}
.all a{display:grid;grid-template-columns:72px 1fr;gap:16px;align-items:center;text-decoration:none;font-weight:600;min-height:72px}.all small{display:block;font-weight:400;font-size:15px}"""
HEAD = lambda title, extra="": f'<!DOCTYPE html>\n<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{E(title)}</title><style>{CSS}</style>{extra}</head><body>'

def picture(cols, path):
    from PIL import Image, ImageDraw
    S = 1200; im = Image.new("RGB", (S, S), "#ffd042"); d = ImageDraw.Draw(im); c = S / 2
    disc = lambda r, f: d.ellipse([c - r, c - r, c + r, c + r], fill=f)
    disc(500, "#24505f"); disc(445, "#f4efe2")
    for i, x in enumerate(cols):
        n = 360 / len(cols); d.pieslice([c - 395, c - 395, c + 395, c + 395], i * n - 57, (i + 1) * n - 57, fill=x)
    im.resize((600, 600), Image.LANCZOS).save(path, optimize=True)

mins = lambda r: r["prep"] + r["cook"]
for id, r in R.items():
    out = ROOT / id; out.mkdir(exist_ok=True); pic = out / "bowl.png"
    if not pic.exists(): picture(r["col"], pic)
    url = f"{BASE}{id}/"
    ld = {"@context": "https://schema.org", "@type": "Recipe", "name": r["name"], "url": url, "image": [url + "bowl.png"], "recipeCategory": r["course"], "recipeCuisine": r["cuisine"], "prepTime": f"PT{r['prep']}M", "cookTime": f"PT{r['cook']}M", "totalTime": f"PT{mins(r)}M", "recipeYield": r["yield"], "recipeIngredient": r["ing"],
          "recipeInstructions": [{"@type": "HowToStep", "position": i + 1, "text": s} for i, s in enumerate(r["steps"] + ([r["tip"]] if r["tip"] else []))]}
    data = json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c")
    li = lambda a: "".join(f"<li>{E(x)}</li>" for x in a)
    (out / "index.html").write_text(HEAD(r["name"], f'<script type="application/ld+json">{data}</script>') + f'<header><div><div><h1>{E(r["name"])}</h1><p>{mins(r)} min, {E(r["yield"])}</p><p><a href="../">All recipes</a></p></div><img src="bowl.png" alt=""></div></header><main><div class="two"><section><h2>Ingredients</h2><ul>{li(r["ing"])}</ul></section><section><h2>Method</h2><ol>{li(r["steps"])}</ol>{"<p class=tip>" + E(r["tip"]) + "</p>" if r["tip"] else ""}</section></div></main></body></html>\n')
rows = "".join(f'<li><a href="{E(i)}/"><img src="{E(i)}/bowl.png" alt=""><span>{E(r["name"])}<small>{E(r["cuisine"])}, {mins(r)} min</small></span></a></li>' for i, r in R.items())
(ROOT / "index.html").write_text(HEAD("Recipes") + f'<header><div><h1>Recipes</h1></div></header><main><ul class="all">{rows}</ul></main></body></html>\n')
(ROOT / ".nojekyll").write_text("")
print(len(R), "recipes built")
