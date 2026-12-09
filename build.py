"""Builds the AERA results website (static HTML for GitHub Pages).  Run:  python build.py
Numbers come from the project's report/numbers.tex and results/*.json (version 1)."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def ver(rel):
    """Content hash for cache-busting, so browsers never mix new pages with an old cached stylesheet or script."""
    with open(os.path.join(HERE, rel), "rb") as fh:
        return hashlib.sha1(fh.read()).hexdigest()[:8]
TITLE = "An Adaptive Attention Framework for Efficient and Reliable Neural Networks"
CODE = "27W18804UH02"

PAGES = [  # slug, nav label, page title
    ("index", "Summary", "Summary"),
    ("problem", "The problem", "The problem"),
    ("aera", "What AERA does", "What AERA does"),
    ("guarantee", "Always right?", "Is the answer always within the limit?"),
    ("tightness", "Error limit", "How close is the error limit to the real error?"),
    ("training", "Training", "Training a model to be cheaper to check"),
    ("budget", "Same work", "Same amount of work, better answers"),
    ("speed", "Speed", "Speed on long inputs"),
    ("limits", "Limits and next steps", "What did not work yet, and what is next"),
]

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Spectral:wght@500;600;700'
         '&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">')

ICON = {
    "eye": '<svg viewBox="0 0 24 24"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>',
    "ruler": '<svg viewBox="0 0 24 24"><path d="M3 17 17 3l4 4L7 21z"/><path d="M7 13l2 2M10 10l2 2M13 7l2 2"/></svg>',
    "shield": '<svg viewBox="0 0 24 24"><path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/></svg>',
}


def shell(slug, title, body, script=""):
    i = [p[0] for p in PAGES].index(slug)
    cur = ' aria-current="page"'
    nav = "".join(
        f'<a href="{s}.html"{cur if s == slug else ""}>{lab}</a>' for s, lab, _ in PAGES)
    pager = ""
    if slug != "index":
        prev_s, _, prev_t = PAGES[i - 1]
        pager = f'<nav class="pager" aria-label="Previous and next"><a href="{prev_s}.html"><span class="label">Previous</span>{prev_t}</a>'
        if i + 1 < len(PAGES):
            nxt_s, _, nxt_t = PAGES[i + 1]
            pager += f'<a class="next" href="{nxt_s}.html"><span class="label">Next</span>{nxt_t}</a>'
        pager += "</nav>"
    page_title = "AERA results" if slug == "index" else f"{title} · AERA results"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{page_title}</title>
<meta name="description" content="Version 1 results of AERA, capstone project {CODE}: {TITLE}.">
{FONTS}
<link rel="stylesheet" href="assets/style.css?v={ver('assets/style.css')}">
</head>
<body>
<header class="bar"><div class="wrap"><a class="brand" href="index.html">AERA <span>results</span></a><nav class="links" aria-label="Sections">{nav}</nav></div></header>
<div class="wrap">
{body}
{pager}
</div>
<footer><div class="wrap"><span>Capstone project <span class="num">{CODE}</span> · M. Chethan Krishna, R. Phanindra Sanjay, S. Gopi Adithya Vardhan Reddy</span><span class="keys">Use <kbd>←</kbd> <kbd>→</kbd> to move between pages · Version 1 · December 2026</span></div></footer>
<script src="assets/charts.js?v={ver('assets/charts.js')}"></script>
{f"<script>{script}</script>" if script else ""}
<script src="assets/anim.js?v={ver('assets/anim.js')}"></script>
</body>
</html>
"""


def head(title, lede, crumb="Back to the <a href=\"index.html\">summary</a>"):
    return f'<div class="head"><p class="crumb">{crumb}</p><h1>{title}</h1><p class="lede">{lede}</p></div>'


# ---------------------------------------------------------------------------- equal-budget results for every model
import json

MODELS = [("mnist_T0", "Digits · T0", "Digits, normal training"),
          ("mnist_T2", "Digits · T2", "Digits, our grouping penalty"),
          ("fashion_T0", "Clothing · T0", "Clothing, normal training"),
          ("fashion_T2", "Clothing · T2", "Clothing, our grouping penalty"),
          ("mnist_T1", "Digits · T1", "Digits, penalty on the limit"),
          ("fashion_T1", "Clothing · T1", "Clothing, penalty on the limit")]
METHODS = [("topk_drop", "Skip"), ("zero_order", "Averages"), ("aeraT", "AERA")]
BUDGETS = [1, 2, 4, 8]
NOTES = {
    "mnist_T2": "This model puts almost all of its attention into one group, so reading even 1 group gives a typical error of exactly 0 for all three methods. The differences show up in the rarer cases, as predictions changed.",
    "mnist_T1": "This model's attention is switched off (uniform), so filling with averages and AERA are exact, while skipping changes many predictions.",
    "fashion_T1": "This model's attention is switched off (uniform), so filling with averages and AERA are exact, while skipping changes many predictions.",
}


def load_equal_budget():
    # Read results/attention_<model>.json from the main project if present; keep a snapshot so the site builds alone.
    snap = os.path.join(HERE, "data", "equal_budget.json")
    src = os.path.join(HERE, "..", "results")
    data = {}
    if os.path.isdir(src):
        for run, _, _ in MODELS:
            f = os.path.join(src, f"attention_{run}.json")
            if not os.path.exists(f):
                continue
            rows = {}
            for r in json.load(open(f))["e2"]:
                if r.get("m") == 64:
                    rows[f"{r['R']}|{r['method']}"] = [r.get("err_median"), r.get("flip_rate"), r.get("acc"), r.get("images")]
            data[run] = rows
        if data:
            os.makedirs(os.path.dirname(snap), exist_ok=True)
            json.dump(data, open(snap, "w"), indent=0)
    if not data:
        data = json.load(open(snap))
    return data


def eb_section():
    data = load_equal_budget()

    def f_err(v):
        if v is None:
            return "–"
        if v == 0:
            return "0"
        return f"{v:.3f}" if v >= 0.001 else f"{v:.1e}"

    def f_pct(v):
        return "–" if v is None else f"{100 * v:.1f}%"

    def best(arr, low):
        target = min(arr) if low else max(arr)
        return [v == target for v in arr]

    tabs, panels = [], []
    for i, (run, short, long) in enumerate(MODELS):
        rows = data.get(run, {})
        exact = rows.get("exact|exact", [None, None, None, None])
        body = []
        for R in BUDGETS:
            vals = {m: rows.get(f"{R}|{m}") for m, _ in METHODS}
            if not all(vals.values()):
                continue
            errs = [vals[m][0] for m, _ in METHODS]
            flips = [vals[m][1] for m, _ in METHODS]
            accs = [vals[m][2] for m, _ in METHODS]
            cells = [f'<td class="num">{R} of 16</td>']
            for arr, fn, low in ((errs, f_err, True), (flips, f_pct, True), (accs, f_pct, False)):
                for v, b in zip(arr, best(arr, low)):
                    cls = "n best" if b else "n"
                    cells.append(f'<td class="{cls}">{fn(v)}</td>')
            body.append("<tr>" + "".join(cells) + "</tr>")
        images = next((v[3] for v in rows.values() if v[3]), 1000)
        note = f'<p class="cap">{NOTES[run]}</p>' if run in NOTES else ""
        on = "true" if i == 0 else "false"
        hidden = "" if i == 0 else " hidden"
        tabs.append(f'<button class="btn" type="button" role="tab" id="tab-{run}" aria-controls="panel-{run}" '
                    f'aria-selected="{on}" aria-pressed="{on}" data-tab="{run}">{short}</button>')
        sub = "".join(f'<th class="n">{lab}</th>' for _ in range(3) for _, lab in METHODS)
        panels.append(
            f'<div class="ebpanel" role="tabpanel" id="panel-{run}" aria-labelledby="tab-{run}"{hidden}>'
            f'<p class="cap"><b>{long}.</b> {images:,} test images. Accuracy with full, exact attention on these images: '
            f'<b class="num">{f_pct(exact[2])}</b>.</p>'
            f'<div class="tbl"><table class="eb"><thead>'
            f'<tr><th rowspan="2">Groups read</th><th colspan="3" class="grp-h">Typical error (lower is better)</th>'
            f'<th colspan="3" class="grp-h">Predictions changed (lower is better)</th>'
            f'<th colspan="3" class="grp-h">Accuracy (higher is better)</th></tr>'
            f'<tr>{sub}</tr></thead><tbody>{"".join(body)}</tbody></table></div>{note}</div>')
    intro = ("The same test on all six trained models, at 1, 2, 4 and 8 of the 16 groups read in full. "
             "<b>Skip</b> reads the top groups and ignores the rest. <b>Averages</b> fills the rest with their average. "
             "<b>AERA</b> fills the rest using its summaries. The best value in each group of columns is highlighted.")
    foot = ("Typical error is the median distance between each method's attention output and the exact output. "
            'Source: <span class="num">results/attention_*.json</span> of the project, 1,000 test images per model.')
    return ('\n  <section id="all-models">\n    <h2>Full results for every model</h2>\n'
            f'    <div class="prose"><p>{intro}</p></div>\n'
            f'    <div class="controls" role="tablist" aria-label="Choose a model">{"".join(tabs)}</div>\n'
            f'    {"".join(panels)}\n'
            f'    <p class="cap">{foot}</p>\n  </section>')


# ---------------------------------------------------------------------------- pages
pages = {}

pages["index"] = (f"""
<div class="hero">
  <div class="meta"><span>Capstone project <b class="num">{CODE}</b></span><span>Review I · December 2026</span><span>Version 1 results</span></div>
  <h1>{TITLE}</h1>
  <p class="lede">Attention is the part of modern AI models that lets every piece of the input look at every other piece. It is powerful but slow on long inputs. Shortcuts make it faster, but they can quietly change the answer. <b>AERA</b> speeds attention up where it safely can, and gives every answer a guaranteed error limit. If it cannot keep within that limit cheaply, it does the full calculation instead.</p>
  <div class="team"><span>M. Chethan Krishna<span class="num">23BAI0093</span></span><span>R. Phanindra Sanjay<span class="num">23BCE2262</span></span><span>S. Gopi Adithya Vardhan Reddy<span class="num">23BAI0122</span></span></div>
  <div class="stats">
    <div class="stat"><span class="label">Always within limit</span><span class="big num">0</span><p>answers went over their error limit, out of 314.6 million</p></div>
    <div class="stat"><span class="label">Same predictions</span><span class="big num" data-count="15000">15,000</span><p>predictions proved identical to the full model's</p></div>
    <div class="stat"><span class="label">Faster</span><span class="big ours num" data-count="6.41" data-dec="2" data-suffix="×">6.41×</span><p>faster than full attention on a long input of 262,144 items</p></div>
    <div class="stat"><span class="label">Less work</span><span class="big ours num" data-count="15.6" data-dec="1" data-suffix="%">15.6%</span><p>of the work needed after special training, down from 91.5%</p></div>
  </div>
  <div class="controls"><a class="start" href="problem.html">Start the walkthrough →</a><span class="keys">or press <kbd>→</kbd></span></div>
</div>
<main class="page">
  <section>
    <h2>Explore the results</h2>
    <div class="cards">
      <a class="card" href="problem.html"><span class="k num">1M</span><strong>The problem</strong><p>One image of 1,024 parts already needs about a million comparisons. Why shortcuts are risky.</p></a>
      <a class="card" href="aera.html"><span class="k num">3</span><strong>What AERA does</strong><p>Three promises, and where we tested them.</p></a>
      <a class="card" href="guarantee.html"><span class="k num">0</span><strong>Is the answer always within the limit?</strong><p>No answer broke its limit, and 15,000 predictions were proved unchanged.</p></a>
      <a class="card" href="tightness.html"><span class="k num">1.0×</span><strong>How close is the error limit?</strong><p>On hard cases the limit is almost exactly the real error. Older limits were up to 10 million times too big.</p></a>
      <a class="card" href="training.html"><span class="k ours num">15.6%</span><strong>Training a model to be cheaper to check</strong><p>A new training method cuts the work from 91.5% to 15.6% with no loss of accuracy.</p></a>
      <a class="card" href="budget.html"><span class="k ours num">4.6%</span><strong>Same work, better answers</strong><p>With equal work, AERA changed 4.6% of predictions; skipping changed 12.0%. Full tables for all six models.</p></a>
      <a class="card" href="speed.html"><span class="k ours num">6.41×</span><strong>Speed on long inputs</strong><p>Faster as inputs get longer, while reading only 13.5% of the stored data.</p></a>
      <a class="card" href="limits.html"><span class="k num">4</span><strong>What did not work yet, and what is next</strong><p>Honest limits of version 1, and the plan for Review II.</p></a>
    </div>
  </section>
  <p class="note">A patent application for the method is being prepared, so this site shows what AERA does and what we measured, not how it computes its error limit.</p>
</main>
""", "")

pages["problem"] = (head("The problem",
    "Attention compares every part of the input with every other part. That makes it accurate, but the work grows very fast as inputs get longer.") + """
<main class="page">
  <section>
    <h2>Why attention is slow</h2>
    <div class="prose"><p>Attention lets every part of the input look at every other part. Take one small image from our tests.</p></div>
    <div class="demo" data-anim="grid1024">
      <div class="demo-row">
        <div><canvas class="img" width="320" height="320" role="img" aria-label="A handwritten 3 cut into 32 by 32 parts, one part being compared with all others"></canvas>
          <p class="cap">A handwritten 3, cut into 32 × 32 = <b>1,024 parts</b>. The red part is compared with every other part, then the next part, and so on.</p></div>
        <div><canvas class="mat" width="256" height="256" role="img" aria-label="Comparison table filling up row by row"></canvas>
          <p class="cap">The comparison table: every part against every part. It fills up one row per part.</p></div>
      </div>
      <div class="controls"><span class="bigcount num counter">1,048,576</span><span class="muted">comparisons for one small image</span><button class="btn" type="button">Replay</button></div>
    </div>
  </section>
  <section>
    <h2>Longer inputs, much more work</h2>
    <div class="prose"><p>If an input has <i>n</i> parts, attention makes <i>n</i> × <i>n</i> comparisons. Move the slider: every time the input gets 4 times longer, the work gets 16 times bigger.</p></div>
    <div class="demo" data-anim="quad">
      <label class="label" for="qsize">Input size</label>
      <input id="qsize" type="range" min="0" max="5" step="1" value="1">
      <div class="qstats">
        <div><span class="label">Parts</span><span class="v num" data-out="n"></span><span class="cap" data-out="what"></span></div>
        <div><span class="label">Comparisons</span><span class="v num" data-out="c"></span><span class="cap" data-out="x"></span></div>
        <div><span class="label">Time at a billion per second</span><span class="v num" data-out="t"></span><span class="cap">for a single attention step</span></div>
      </div>
      <div class="qbar"><i></i></div>
      <p class="cap">The bar shows the number of comparisons on a log scale, from 256 parts up to 262,144 parts.</p>
    </div>
  </section>
  <section>
    <h2>Shortcuts and their risk</h2>
    <div class="prose"><p>Many research groups have built shortcuts. They all save work, but they differ in one important way: whether they know how wrong their answer might be.</p></div>
    <div class="tbl"><table>
      <thead><tr><th>Approach</th><th>Examples</th><th>Saves work?</th><th>Knows how wrong it is?</th><th>Always within a set limit?</th></tr></thead>
      <tbody>
        <tr><td>Full attention</td><td>FlashAttention</td><td class="no">No</td><td>Not needed, it is exact</td><td class="yes">Yes, exact</td></tr>
        <tr><td>Skip parts that look unimportant</td><td>Quest, MoBA, NSA, BiFormer</td><td class="yes">Yes</td><td class="no">No</td><td class="no">No</td></tr>
        <tr><td>Fill skipped parts with averages</td><td>PISA, SVG-EAR, MuSe</td><td class="yes">Yes</td><td class="some">Only roughly, afterwards</td><td class="no">No</td></tr>
        <tr><td>Check using random samples</td><td>vAttention</td><td class="yes">Yes</td><td class="yes">Yes</td><td class="some">Almost: fails with a small chance</td></tr>
        <tr><td>Exact check of what was skipped</td><td>Top-k theory</td><td class="some">Little</td><td class="yes">Yes</td><td class="some">Yes, but must look at everything first</td></tr>
        <tr class="ours"><td><b>AERA (ours)</b></td><td>This project</td><td class="yes">Yes, when the data allows</td><td class="yes">Yes, for every answer</td><td class="yes">Yes, always</td></tr>
      </tbody>
    </table></div>
    <p class="muted">Based on our review of 58 research papers (2017 to 2026).</p>
  </section>
  <section>
    <h2>Why it matters</h2>
    <div class="prose">
      <p>A shortcut that skips the wrong part does not warn anyone. In a chatbot that may mean a missed fact. In a medical tool, such as one that outlines a foot ulcer in a photo, it may mean a wrong outline that nobody notices.</p>
      <p>We wanted a method that is fast when it can be, and that always tells you how close its answer is to the full, exact answer.</p>
    </div>
  </section>
</main>
""", "")

pages["aera"] = (head("What AERA does",
    "AERA is a drop-in replacement for attention. It makes three promises for every single answer.") + f"""
<main class="page">
  <section>
    <div class="three">
      <div class="promise"><span class="icon">{ICON['eye']}</span><h3>It reads only what it needs</h3><p>AERA keeps a small summary of each group of stored items. It reads a group in full only when the summary is not precise enough.</p></div>
      <div class="promise"><span class="icon">{ICON['ruler']}</span><h3>Every answer has an error limit</h3><p>With each answer, AERA reports how far, at most, it can be from the exact answer. You choose the allowed error.</p></div>
      <div class="promise"><span class="icon">{ICON['shield']}</span><h3>It never breaks the limit</h3><p>If it cannot stay within the limit cheaply, it does the full calculation. It can be slower, but never silently wrong.</p></div>
    </div>
  </section>
  <section>
    <h2>See the difference</h2>
    <div class="prose"><p>Sixteen groups of stored items. One group hides a key item (red). Every method may read only 3 groups in full. Try each one.</p></div>
    <div class="demo" data-anim="shortcut">
      <div class="controls"><button class="btn" type="button" data-mode="skip">Skip the rest</button><button class="btn" type="button" data-mode="avg">Fill with averages</button><button class="btn" type="button" data-mode="aera">AERA</button><button class="btn" type="button" data-mode="messy">AERA on messy data</button></div>
      <div class="svgwrap"><svg role="img" aria-label="Sixteen groups of items; highlighted groups are read in full"></svg></div>
      <div class="res" aria-live="polite"></div>
      <p class="cap">An illustration of the idea, not measured data. The measured results are on the next pages.</p>
    </div>
  </section>
  <section>
    <h2>Where we tested it</h2>
    <div class="tbl"><table>
      <thead><tr><th>Test</th><th>What it is</th><th>Size</th></tr></thead>
      <tbody>
        <tr><td>Synthetic data</td><td>Made-up inputs with known structure, to test the error limit itself</td><td class="num">20,000 groups</td></tr>
        <tr><td>Small image models</td><td>A vision transformer that reads handwritten digits (MNIST) and clothing pictures (Fashion-MNIST)</td><td class="num">135,562 parameters, 1,024 parts per image</td></tr>
        <tr><td>Long inputs</td><td>One new item compared against a long stored history, as in a chatbot writing text</td><td class="num">up to 262,144 items</td></tr>
        <tr><td>A real language model</td><td>The stored history of Qwen2.5-0.5B, a public chatbot model</td><td class="num">4,096 words, 336 attention heads</td></tr>
      </tbody>
    </table></div>
  </section>
  <section>
    <h2>Three ways of training the image model</h2>
    <div class="tbl"><table>
      <thead><tr><th>Name</th><th>How it was trained</th></tr></thead>
      <tbody>
        <tr><td><b>T0</b></td><td>Normal training with full attention.</td></tr>
        <tr><td><b>T1</b></td><td>Normal training plus a penalty when the error limit is large.</td></tr>
        <tr><td><b>T2</b></td><td>Normal training plus a penalty that encourages similar items to sit in the same group. This is our new training method.</td></tr>
      </tbody>
    </table></div>
    <p class="muted">All three are later run with AERA. The <a href="training.html">training page</a> shows what each one changed.</p>
  </section>
  <section>
    <h2>Next use: diabetic foot ulcers</h2>
    <div class="prose"><p>The planned real-world test is the DFUC 2022 dataset: 2,000 photos of feet with diabetic ulcers, each with an outline drawn by doctors. The model must outline the ulcer. AERA should make that cheaper while proving which pixels get exactly the same result as the full model.</p></div>
  </section>
  <p class="note">How AERA computes its error limit is the subject of a patent application, so the inner workings are not shown here.</p>
</main>
""", "")

pages["guarantee"] = (head("Is the answer always within the limit?",
    "A guarantee is only worth something if it is never broken. We checked every answer against the exact answer.") + """
<main class="page">
  <section>
    <div class="qstats" style="grid-template-columns:repeat(2,minmax(0,1fr))">
      <div><span class="label">Answers checked on the trained models</span><span class="v num" data-count="314572800" data-dur="2200">314,572,800</span></div>
      <div><span class="label">Went over the limit</span><span class="v num" style="color:var(--good)">0</span></div>
    </div>
    <div class="prose"><p>For every one of these answers we also computed the exact answer and measured the real error. None was over its limit. The other tests below add more than a million further checks, also with none over the limit.</p></div>
    <div class="tbl"><table>
      <thead><tr><th>Where we checked</th><th class="n">Answers checked</th><th class="n">Over the limit</th></tr></thead>
      <tbody>
        <tr><td>Six trained image models, every attention layer</td><td class="n">314,572,800</td><td class="n">0</td></tr>
        <tr><td>Real language model (Qwen2.5-0.5B)</td><td class="n">1,032,192</td><td class="n">0</td></tr>
        <tr><td>Long inputs, up to 262,144 stored items</td><td class="n">576</td><td class="n">0</td></tr>
        <tr><td>Synthetic groups</td><td class="n">20,000</td><td class="n">0</td></tr>
      </tbody>
    </table></div>
  </section>
  <section>
    <h2>Same prediction as the full model</h2>
    <div class="prose"><p>For a classifier, the question that matters is simple: does the model still give the same answer? AERA can prove this. It keeps doing more exact work until it is certain the predicted class cannot change.</p></div>
    <div class="demo" data-anim="dots" data-cols="150" data-rows="100">
      <canvas width="600" height="400" role="img" aria-label="15,000 dots, all green"></canvas>
      <div class="controls"><span class="bigcount num" style="color:var(--good)" data-count="15000" data-dur="3000">15,000</span><span class="muted">test predictions, each a dot. Green means proved identical to the full model: all of them.</span><button class="btn" type="button">Replay</button></div>
    </div>
    <figure>
      <div class="legend"><span><i class="sw box bg-ours"></i>AERA, sharing the work by importance</span><span><i class="sw box bg-base"></i>Same error limit for every part</span></div>
      <div class="chart" id="chDec" role="img" aria-label="Share of work needed to prove each prediction"></div>
      <figcaption>Share of the full work needed to prove each prediction, 1,000 test images per model. Putting the work where it affects the final answer costs less than a fixed limit everywhere. The model trained with T2 needs about eight times less work on digits.</figcaption>
    </figure>
  </section>
</main>
""", """
AeraCharts.bars(document.getElementById('chDec'), {
  groups: ['Digits, T0', 'Digits, T2', 'Clothing, T0', 'Clothing, T2'], y: [0, 100], yTicks: [0, 25, 50, 75, 100],
  yFmt: v => v + '%', yLabel: 'share of work', labelFmt: v => v.toFixed(1) + '%',
  series: [{ cls: 's-ours', vals: [82.5, 10.2, 69.4, 25.0] }, { cls: 's-base', vals: [87.3, 12.9, 74.1, 28.7] }]
});
""")

pages["tightness"] = (head("How close is the error limit to the real error?",
    "A limit that is far too large is safe but useless, like a weather forecast of 20 °C, give or take 30 degrees. A good limit is close to the real error.") + """
<main class="page">
  <section>
    <div class="demo" data-anim="forecast">
      <div class="svgwrap"><svg role="img" aria-label="Two forecasts: 20 degrees give or take 30, and 20 degrees give or take 1; the real value 20.6 lies in both"></svg></div>
      <p class="cap">Both forecasts are correct, because the real temperature is inside both ranges. Only the narrow one is useful. A good error limit is like the narrow one.</p>
    </div>
  </section>
  <section>
    <div class="prose"><p>We grouped 20,000 test cases by how spread out the items in a group are. Spread-out groups are the hard cases. For each case we divided the error limit by the real error. A value of 1 means the limit is exactly right.</p></div>
    <figure>
      <div class="legend"><span><i class="sw box bg-zero"></i>Earlier method (average + older limit)</span><span><i class="sw box bg-base"></i>Earlier method (better estimate + older limit)</span><span><i class="sw box bg-ours"></i>AERA</span></div>
      <div class="chart" id="chTight" role="img" aria-label="Error limit divided by real error, by how spread out the group is"></div>
      <figcaption>Log scale: each step up is ten times larger. For hard cases (spread above 1), AERA's limit is 1.0 to 1.3 times the real error. The older limits are between 60 and 10 million times too large. For very easy cases all errors are tiny, so the ratio matters little there.</figcaption>
    </figure>
  </section>
  <section>
    <h2>Why this matters</h2>
    <div class="prose"><p>A limit that is too large makes the method think it is less accurate than it really is, so it reads more data than needed. A close limit means less work for the same guarantee. On the trained image models, AERA's limit stayed within about 8 to 16 times the real error, and it moved up and down with the real error (rank correlation 0.74 to 0.99).</p></div>
  </section>
</main>
""", """
AeraCharts.bars(document.getElementById('chTight'), {
  groups: ['under 0.25', '0.25 to 0.5', '0.5 to 1', '1 to 2', '2 to 4', 'over 4'], y: [0.5, 3e8], ylog: true,
  yTicks: [1, 10, 100, 1000, 1e4, 1e5, 1e6, 1e7, 1e8], H: 320,
  yLabel: 'limit ÷ real error', xLabel: 'how spread out the group is',
  series: [{ cls: 's-zero', vals: [1.53, 2.90, 8.43, 62.7, 2699, 1.07e7] },
           { cls: 's-base', vals: [67.6, 121.6, 307.9, 1663, 39418, 9.24e7] },
           { cls: 's-ours', vals: [9.48, 3.90, 2.09, 1.27, 1.02, 1.00] }]
});
""")

pages["training"] = (head("Training a model to be cheaper to check",
    "AERA works on any trained model. But a model can also be trained so that AERA needs much less work on it.") + """
<main class="page">
  <section>
    <h2>Accuracy stays the same</h2>
    <div class="tbl"><table>
      <thead><tr><th>Images</th><th>Training</th><th class="n">Test accuracy</th><th class="n">Accuracy if attention is replaced by a plain average</th></tr></thead>
      <tbody>
        <tr><td>Digits</td><td>T0 · normal</td><td class="n">98.65%</td><td class="n">57.1%</td></tr>
        <tr class="flag"><td>Digits</td><td>T1 · penalty on the limit</td><td class="n">98.14%</td><td class="n">97.9%</td></tr>
        <tr><td>Digits</td><td>T2 · our grouping penalty</td><td class="n">98.78%</td><td class="n">14.3%</td></tr>
        <tr><td>Clothing</td><td>T0 · normal</td><td class="n">89.90%</td><td class="n">72.2%</td></tr>
        <tr class="flag"><td>Clothing</td><td>T1 · penalty on the limit</td><td class="n">88.18%</td><td class="n">89.0%</td></tr>
        <tr><td>Clothing</td><td>T2 · our grouping penalty</td><td class="n">88.71%</td><td class="n">74.1%</td></tr>
      </tbody>
    </table></div>
    <div class="prose"><p>The last column checks whether attention is still doing useful work. If replacing it with a plain average gives the same accuracy, attention has stopped helping. That is what happened with T1 (rows in red): the model learned to switch attention off, which makes the limit trivially small. T2 keeps attention useful and keeps accuracy.</p></div>
  </section>
  <section>
    <h2>Much less work with T2</h2>
    <div class="demo" data-anim="groups">
      <div class="demo-row">
        <div><span class="label">Normal training (T0)</span><div class="ggrid" data-read="59"></div><p class="cap"><b class="num">59 of 64</b> groups read in full (91.5%)</p></div>
        <div><span class="label">With our grouping penalty (T2)</span><div class="ggrid t2" data-read="10"></div><p class="cap"><b class="num">10 of 64</b> groups read in full (15.6%)</p></div>
      </div>
      <div class="controls"><button class="btn" type="button">Replay</button><span class="cap">Digit model, last attention layer, allowed error 0.03. Squares show the share of groups, out of 64.</span></div>
    </div>
    <figure>
      <div class="legend"><span><i class="sw bg-base"></i>Digits, T0</span><span><i class="sw bg-ours"></i>Digits, T2</span><span><i class="sw bg-base" style="opacity:.55"></i>Clothing, T0 (dashed)</span><span><i class="sw bg-ours" style="opacity:.55"></i>Clothing, T2 (dashed)</span></div>
      <div class="chart" id="chRef" role="img" aria-label="Share of groups read in full against the allowed error"></div>
      <figcaption>Share of groups AERA had to read in full in the last attention layer, for different allowed errors. A larger allowed error means less work. At an allowed error of 0.03, T2 cuts the work from 91.5% to 15.6% on digits, and from 84.7% to 32.8% on clothing.</figcaption>
    </figure>
  </section>
</main>
""", """
const taus = [0.003, 0.01, 0.03, 0.1], tp = a => taus.map((t, i) => [t, a[i]]);
AeraCharts.lines(document.getElementById('chRef'), {
  x: [0.0025, 0.12], xlog: true, y: [0, 100], xTicks: taus, yTicks: [0, 25, 50, 75, 100], yFmt: v => v + '%',
  xLabel: 'allowed error', yLabel: 'groups read in full',
  series: [
    { cls: 's-base', pts: tp([99.0, 96.1, 91.5, 83.5]), endLabel: '83.5%' },
    { cls: 's-ours', pts: tp([18.6, 17.1, 15.6, 13.9]), endLabel: '13.9%' },
    { cls: 's-base', pts: tp([95.8, 91.2, 84.7, 74.9]), dash: true, op: 0.6 },
    { cls: 's-ours', pts: tp([43.2, 38.2, 32.8, 26.4]), dash: true, op: 0.6 }
  ]
});
""")

pages["budget"] = (head("Same amount of work, better answers",
    "We gave three methods exactly the same amount of work: read 1, 2 or 4 of the 16 groups in full. The only difference is what they do with the groups they did not read.") + """
<main class="page">
  <section>
    <div class="demo" data-anim="flips">
      <div class="controls"><span class="muted">Groups read in full:</span><button class="btn" type="button" data-budget="1">1 of 16</button><button class="btn" type="button" data-budget="2">2 of 16</button><button class="btn" type="button" data-budget="4">4 of 16</button></div>
      <div class="fpanels">
        <div class="fpanel"><span class="label">Skip the rest</span><canvas width="400" height="250" role="img" aria-label="Changed predictions when skipping"></canvas><span class="fnum num"></span></div>
        <div class="fpanel"><span class="label">Fill with averages</span><canvas width="400" height="250" role="img" aria-label="Changed predictions when filling with averages"></canvas><span class="fnum num"></span></div>
        <div class="fpanel"><span class="label">AERA</span><canvas width="400" height="250" role="img" aria-label="Changed predictions with AERA"></canvas><span class="fnum num"></span></div>
      </div>
      <p class="cap">Each dot is one of 1,000 test images (digit model, T0). Red dots are images whose prediction changed compared with the full model.</p>
    </div>
  </section>
  <section>
    <div class="legend"><span><i class="sw box bg-base"></i>Skip the rest</span><span><i class="sw box bg-zero"></i>Fill the rest with averages</span><span><i class="sw box bg-ours"></i>AERA</span></div>
    <div class="two">
      <figure><span class="label">Typical error in the output</span><div class="chart" id="chErr" role="img" aria-label="Typical error by groups read"></div></figure>
      <figure><span class="label">Predictions that changed</span><div class="chart" id="chFlip" role="img" aria-label="Changed predictions by groups read"></div></figure>
    </div>
    <div class="prose">
      <p>Digit model (T0), 1,000 test images. When only 1 of 16 groups is read, AERA's error is about half that of skipping, and 4.6% of its predictions change, against 12.0% for skipping.</p>
      <p>On the clothing model trained with T2 the gap is wider: 4.4% of predictions change with AERA, against 19.7% when skipping.</p>
      <p>When the answer must not change at all, AERA does not need a fixed budget: it proves the prediction is unchanged (see <a href="guarantee.html">the guarantee page</a>).</p>
    </div>
  </section>
""" + eb_section() + """
</main>
""", """
document.querySelectorAll('[data-tab]').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('[data-tab]').forEach(x => { const on = x === b; x.setAttribute('aria-pressed', on); x.setAttribute('aria-selected', on); });
  document.querySelectorAll('.ebpanel').forEach(p => { p.hidden = p.id !== 'panel-' + b.dataset.tab; });
}));
const G = ['1 of 16', '2 of 16', '4 of 16'];
AeraCharts.bars(document.getElementById('chErr'), {
  W: 420, H: 280, m: { l: 48 }, groups: G, y: [0, 0.55], yTicks: [0, 0.1, 0.2, 0.3, 0.4, 0.5], yFmt: v => v.toFixed(1),
  labelFmt: v => v < 0.1 ? v.toFixed(3) : v.toFixed(2),
  series: [{ cls: 's-base', vals: [0.488, 0.343, 0.235] }, { cls: 's-zero', vals: [0.385, 0.252, 0.141] }, { cls: 's-ours', vals: [0.25, 0.167, 0.0875] }]
});
AeraCharts.bars(document.getElementById('chFlip'), {
  W: 420, H: 280, m: { l: 48 }, groups: G, y: [0, 14], yTicks: [0, 4, 8, 12], yFmt: v => v + '%',
  labelFmt: v => v.toFixed(1) + '%',
  series: [{ cls: 's-base', vals: [12.0, 4.8, 2.0] }, { cls: 's-zero', vals: [4.6, 2.0, 1.1] }, { cls: 's-ours', vals: [4.6, 1.5, 0.5] }]
});
""")

pages["speed"] = (head("Speed on long inputs",
    "When a chatbot writes each new word, that word is compared with everything stored so far. We timed this for stored histories of up to 262,144 items.") + """
<main class="page">
  <section>
    <div class="demo" data-anim="race">
      <div class="controls"><button class="btn" type="button" data-speed="6.41" aria-pressed="true">Grouped data</button><button class="btn" type="button" data-speed="4.49">Smoothly changing data</button><button class="btn" type="button" data-speed="0.86">Random data</button><button class="btn primary go" type="button">Race again</button></div>
      <div class="lane"><span>Full attention</span><span class="track"><i></i></span><b></b></div>
      <div class="lane aera"><span>AERA</span><span class="track"><i></i></span><b></b></div>
      <div class="res" aria-live="polite"></div>
      <p class="cap">262,144 stored items, one processor core. The race uses our measured speed-ups; real times are a few milliseconds.</p>
    </div>
  </section>
  <section>
    <figure>
      <div class="legend"><span><i class="sw bg-ours"></i>Grouped data</span><span><i class="sw bg-acc"></i>Smoothly changing data</span><span><i class="sw bg-base"></i>Random data, no structure</span></div>
      <div class="chart" id="chSpeed" role="img" aria-label="Speed-up against number of stored items"></div>
      <figcaption>How many times faster AERA is than full attention, on one processor core. Above the dashed line AERA is faster. The gain grows as the input gets longer.</figcaption>
    </figure>
  </section>
  <section>
    <h2>At 262,144 stored items</h2>
    <div class="tbl"><table>
      <thead><tr><th>Kind of data</th><th class="n">Speed-up</th><th class="n">Data read</th><th>Stayed within the limit?</th></tr></thead>
      <tbody>
        <tr><td>Grouped data</td><td class="n">6.41×</td><td class="n">13.5%</td><td class="yes">Yes, every time</td></tr>
        <tr><td>Smoothly changing data</td><td class="n">4.49×</td><td class="n">23.2%</td><td class="yes">Yes, every time</td></tr>
        <tr><td>Random data</td><td class="n">0.86×</td><td class="n">all of it</td><td class="yes">Yes, every time</td></tr>
      </tbody>
    </table></div>
    <div class="prose"><p>Random data has no structure to use, so AERA reads everything and is a little slower than full attention, but its answer is still guaranteed. Below about 16,000 stored items AERA is slower than full attention in our current code, because each call has a fixed setup cost.</p></div>
  </section>
</main>
""", """
const n = [4096, 16384, 65536, 262144], np = a => n.map((v, i) => [v, a[i]]);
AeraCharts.lines(document.getElementById('chSpeed'), {
  x: [3000, 360000], xlog: true, y: [0, 7], ref: 1, refLabel: 'same speed', xTicks: n, xFmt: v => (v / 1024) + 'k',
  yTicks: [0, 1, 2, 3, 4, 5, 6, 7], yFmt: v => v + '×', xLabel: 'stored items', yLabel: 'times faster',
  series: [
    { cls: 's-ours', pts: np([0.33, 1.03, 1.90, 6.41]), endLabel: '6.41×' },
    { cls: 's-acc', pts: np([0.27, 0.67, 1.85, 4.49]), endLabel: '4.49×' },
    { cls: 's-base', pts: np([0.19, 0.51, 0.65, 0.86]) }
  ]
});
""")

pages["limits"] = (head("What did not work yet, and what is next",
    "Version 1 shows the idea works and is safe. It also showed clear limits, which shape the next version.") + """
<main class="page">
  <section>
    <h2>What did not work yet</h2>
    <ul class="plain">
      <li><b>No saving yet on a real chatbot model.</b> On Qwen2.5-0.5B, AERA still read 99.9% of the data. Inside each group the items differ too much, and our summary overestimates the spread about 4.4 times. Even a perfect summary would still read 80.8%, so this needs a new idea, not just tuning.</li>
      <li><b>One training idea backfired.</b> Penalising the error limit directly (T1) taught the model to switch attention off. Our grouping penalty (T2) fixed this.</li>
      <li><b>Short inputs are slower.</b> Below about 16,000 stored items our code is slower than full attention. A dedicated GPU program is needed.</li>
      <li><b>Small tests so far.</b> One training run per model, small image datasets, and a laptop processor only.</li>
    </ul>
  </section>
  <section>
    <h2>Next steps, towards Review II</h2>
    <ul class="plain">
      <li>Diabetic foot ulcer outlining on DFUC 2022, compared against U-Net, CBAM, ECA and full attention, using Dice, IoU, Boundary F1, speed and memory.</li>
      <li>A map showing which pixels are proved to get the same result as the full model.</li>
      <li>Better summaries and smarter grouping for chatbot models.</li>
      <li>A GPU version for real time savings on short and medium inputs.</li>
      <li>File a provisional patent before any paper or public talk.</li>
    </ul>
  </section>
  <section>
    <h2>Review schedule</h2>
    <div class="tbl"><table>
      <thead><tr><th>Date</th><th>Review</th><th>What we will show</th></tr></thead>
      <tbody>
        <tr><td class="num">9–11 Dec 2026</td><td>Review I</td><td>Project domain and title, literature review, version 1 results</td></tr>
        <tr><td class="num">28–29 Jan 2027</td><td>Review II</td><td>Method complete, 50–60% of the implementation, first foot-ulcer results</td></tr>
        <tr><td class="num">17 Mar 2027</td><td>Project Expo</td><td>Live demo</td></tr>
        <tr><td class="num">22–23 Apr 2027</td><td>Review III</td><td>Full results, final report, paper submission</td></tr>
      </tbody>
    </table></div>
  </section>
</main>
""", "")

for slug, label, title in PAGES:
    body, script = pages[slug]
    with open(os.path.join(HERE, f"{slug}.html"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(shell(slug, title, body, script))
print("built", len(PAGES), "pages")
