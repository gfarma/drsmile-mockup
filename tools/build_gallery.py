# Χτίζει τις σελίδες «Gallery περιστατικών» (μία ανά κατηγορία + gallery.html) από τις
# φωτογραφίες στο assets/gallery/<slug>/ (σειρά = αριθμός στο όνομα αρχείου), και δένει το
# μενού «Gallery περιστατικών» σε όλες τις σελίδες.
#
# Νέες φωτογραφίες από την πελάτισσα:
#   python tools/build_gallery.py --import <φάκελος> <slug>   (μικραίνει σε webp και αριθμεί)
#   python tools/build_gallery.py                              (ξαναχτίζει σελίδες + μενού)
# Αφαίρεση φωτογραφίας = σβήνεις το αρχείο από assets/gallery/<slug>/ και ξανατρέχεις.
#
# ΚΑΝΟΝΑΣ: οι τίτλοι είναι αυτούσιοι από τα emails της (feedback_drsmile_client_text_verbatim).
import io, os, re, sys, html, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
E = html.escape

CATS = [  # (slug, τίτλος όπως στο θέμα του email της)
    ("emfraxeis", "Εμφράξεις σύνθετης ρητίνης - Επένθετα"),
    ("fastbraces", "Ορθοδοντική Fastbraces"),
    ("prosthetiki", "Προσθετική (κινητή, ακίνητη, επί εμφυτευμάτων)"),
]
MENU_TITLE = "Gallery περιστατικών"

def num(f):
    m = re.findall(r"\d+", os.path.basename(f))
    return int(m[0]) if m else 10**9

def import_photos(src, slug, max_side=1400):
    from PIL import Image, ImageOps
    dst = os.path.join("assets", "gallery", slug)
    os.makedirs(dst, exist_ok=True)
    start = max([num(f) for f in glob.glob(dst + "/*.webp")] or [0])
    fs = sorted([f for f in glob.glob(src + "/*") if re.search(r"\.(jpe?g|png|webp)$", f, re.I)], key=num)
    for i, f in enumerate(fs, 1):
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        im.thumbnail((max_side, max_side), Image.LANCZOS)
        out = os.path.join(dst, "%02d.webp" % (start + i))
        im.save(out, "WEBP", quality=80)
        print(os.path.basename(f), "->", out, im.size)

if len(sys.argv) == 4 and sys.argv[1] == "--import":
    import_photos(sys.argv[2], sys.argv[3])

def photos(slug):
    from PIL import Image
    out = []
    for f in sorted(glob.glob("assets/gallery/%s/*.webp" % slug), key=num):
        w, h = Image.open(f).size
        out.append((f.replace("\\", "/"), w, h))
    return out

def url(slug): return "gallery-%s.html" % slug

CSS = """<style id="gallery-css">
.gal-tabs{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin:26px 0 8px}
.gal-tabs a{padding:10px 20px;border:1px solid var(--line);border-radius:999px;font-size:13.5px;font-weight:600;color:var(--charcoal-2);background:var(--warm-white);transition:.25s}
.gal-tabs a:hover,.gal-tabs a.on{background:var(--gold-deep);border-color:var(--gold-deep);color:#fff}
.cases{columns:3 300px;column-gap:18px}
.case{break-inside:avoid;margin:0 0 18px;border-radius:18px;overflow:hidden;border:1px solid var(--line);background:var(--warm-white);cursor:zoom-in;display:block;width:100%;padding:0;transition:.3s}
.case:hover{transform:translateY(-3px);box-shadow:0 24px 50px -34px rgba(60,44,12,.5)}
.case img{width:100%;height:auto;display:block}
.gal-cat{margin-top:46px}
.gal-cat:first-child{margin-top:0}
.gal-cat h2{font-family:var(--fs);font-weight:400;font-size:clamp(26px,3vw,38px);margin-bottom:18px;display:flex;justify-content:space-between;align-items:baseline;gap:16px;flex-wrap:wrap}
.gal-cat h2 a{font-family:var(--sans);font-size:13.5px;font-weight:600;color:var(--gold-deep)}
.lb{position:fixed;inset:0;z-index:20000;background:rgba(20,18,16,.92);display:none;align-items:center;justify-content:center;padding:56px 64px}
.lb.on{display:flex}
.lb img{max-width:100%;max-height:100%;border-radius:10px}
.lb button{position:absolute;background:rgba(255,255,255,.12);border:0;color:#fff;width:48px;height:48px;border-radius:50%;font-size:24px;cursor:pointer;display:grid;place-items:center}
.lb .x{top:16px;right:16px}.lb .p{left:12px;top:50%;transform:translateY(-50%)}.lb .n{right:12px;top:50%;transform:translateY(-50%)}
@media(max-width:560px){.lb{padding:60px 10px}.lb .p,.lb .n{top:auto;bottom:12px;transform:none}}
</style>"""

LB = """<div class="lb" id="lb" role="dialog" aria-label="Φωτογραφία περιστατικού"><button class="x" aria-label="Κλείσιμο"><i class="ti ti-x"></i></button><button class="p" aria-label="Προηγούμενη"><i class="ti ti-chevron-left"></i></button><img alt=""><button class="n" aria-label="Επόμενη"><i class="ti ti-chevron-right"></i></button></div>
<script>(()=>{const lb=document.getElementById('lb'),im=lb.querySelector('img');let list=[],i=0;const show=()=>{im.src=list[i]};document.querySelectorAll('.case').forEach(b=>b.addEventListener('click',()=>{list=[...b.closest('.cases').querySelectorAll('.case')].map(x=>x.dataset.full);i=list.indexOf(b.dataset.full);show();lb.classList.add('on')}));const close=()=>lb.classList.remove('on');lb.querySelector('.x').onclick=close;lb.onclick=e=>{if(e.target===lb)close()};lb.querySelector('.p').onclick=e=>{e.stopPropagation();i=(i-1+list.length)%list.length;show()};lb.querySelector('.n').onclick=e=>{e.stopPropagation();i=(i+1)%list.length;show()};addEventListener('keydown',e=>{if(!lb.classList.contains('on'))return;if(e.key==='Escape')close();if(e.key==='ArrowLeft')lb.querySelector('.p').click();if(e.key==='ArrowRight')lb.querySelector('.n').click()})})()</script>"""

def cases(slug, title):
    return '<div class="cases">%s</div>' % "".join(
        '<button type="button" class="case" data-full="%s"><img src="%s" alt="%s, περιστατικό %d" loading="lazy" width="%d" height="%d"></button>'
        % (f, f, E(title), k, w, h) for k, (f, w, h) in enumerate(photos(slug), 1))

def tabs(cur):
    return '<nav class="gal-tabs">%s</nav>' % "".join(
        '<a href="%s"%s>%s</a>' % (url(s), ' class="on"' if s == cur else "", E(t)) for s, t in CATS)

base = io.open("space.html", encoding="utf-8").read()
HEAD = base[:base.index('<header class="wrap page-hero">')]
HEAD = re.sub(r'<div class="draft">.*?</div>\n', "", HEAD, count=1).replace(' class="here"', "")
HEAD = HEAD.replace("</head>", CSS + "\n</head>", 1) if 'id="gallery-css"' not in HEAD else HEAD
TAIL = base[base.index('<div class="fab-stack">'):]
TAIL = TAIL.replace("</body>", LB + "\n</body>", 1)

def page(fname, title, body):
    h = re.sub(r"<title>.*?</title>", "<title>%s | DrSmile Πολυοδοντιατρείο, Εύοσμος Θεσσαλονίκης</title>" % E(title), HEAD)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % E(title + ": φωτογραφίες περιστατικών από το DrSmile Πολυοδοντιατρείο στον Εύοσμο Θεσσαλονίκης."), h)
    io.open(fname, "w", encoding="utf-8", newline="").write(h + body + TAIL)

crumb = lambda *x: '<nav class="wrap crumbs" style="font-size:12.5px;color:var(--muted);padding-top:26px;display:flex;gap:6px;justify-content:center;flex-wrap:wrap">%s</nav>\n' % ' <span>/</span> '.join(x)
home = '<a href="index-v10.html" style="color:var(--gold-deep)">Αρχική</a>'
gal = '<a href="gallery.html" style="color:var(--gold-deep)">%s</a>' % MENU_TITLE

# gallery.html: όλες οι κατηγορίες
body = crumb(home, "<span>%s</span>" % MENU_TITLE)
body += '<header class="wrap page-hero"><span class="label">DrSmile</span><h1>%s</h1>%s</header>\n' % (MENU_TITLE, tabs(None))
body += '<section class="sec"><div class="wrap">%s</div></section>\n' % "".join(
    '<div class="gal-cat"><h2>%s <a href="%s">Όλες οι φωτογραφίες →</a></h2>%s</div>' % (E(t), url(s), cases(s, t)) for s, t in CATS)
page("gallery.html", MENU_TITLE, body)
for s, t in CATS:
    body = crumb(home, gal, "<span>%s</span>" % E(t))
    body += '<header class="wrap page-hero"><span class="label">%s</span><h1>%s</h1>%s</header>\n' % (MENU_TITLE, E(t), tabs(s))
    body += '<section class="sec"><div class="wrap">%s</div></section>\n' % cases(s, t)
    page(url(s), t, body)

# μενού «Gallery περιστατικών» σε όλες τις σελίδες
DM = '<!--gal-menu-->' + "".join('<a href="%s">%s</a>' % (url(s), E(t)) for s, t in CATS) + '<!--/gal-menu-->'
n_pages = 0
for f in sorted(glob.glob("*.html")):
    if f.startswith("index-v") and f != "index-v10.html" or f in ("index.html", "services-options.html"):
        continue
    t = io.open(f, encoding="utf-8").read()
    if MENU_TITLE not in t:
        continue
    t = re.sub(r'<a href="[^"]*">%s <i class="ti ti-chevron-down"></i></a>' % MENU_TITLE,
               '<a href="gallery.html">%s <i class="ti ti-chevron-down"></i></a>' % MENU_TITLE, t)
    for tag in ("nav-sub", "mnav-sub"):
        pat = r'(%s <i class="ti ti-chevron-down"></i></(?:a|button)>\s*<div class="%s">)(.*?)(</div>)' % (MENU_TITLE, tag)
        t = re.sub(pat, lambda m: m.group(1) + DM + m.group(3), t, flags=re.S)
    io.open(f, "w", encoding="utf-8", newline="").write(t)
    n_pages += 1
print("gallery:", {s: len(photos(s)) for s, _ in CATS}, "· μενού σε", n_pages, "σελίδες")
