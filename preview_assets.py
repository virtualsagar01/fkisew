from pathlib import Path
from html import escape


ROOT = Path(__file__).resolve().parent
EXTENSIONS = {".svg", ".png", ".webp", ".jpg", ".jpeg", ".xml"}


def is_asset(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in EXTENSIONS


files = sorted(
    (path for path in ROOT.rglob("*") if is_asset(path) and ".git" not in path.parts),
    key=lambda path: str(path).lower(),
)

cards = []
for path in files:
    relative = path.relative_to(ROOT).as_posix()
    extension = path.suffix.lower().lstrip(".")
    name = escape(path.name)
    escaped_relative = escape(relative, quote=True)
    size = path.stat().st_size

    if extension in {"svg", "png", "webp", "jpg", "jpeg"}:
        preview = f'<img loading="lazy" src="{escaped_relative}" alt="{name}" />'
    else:
        preview = f'<div class="xml-preview"><span>Android XML</span><a href="{escaped_relative}" target="_blank">Open source</a></div>'

    cards.append(
        f'''
        <article class="card" data-name="{name.lower()}" data-path="{escaped_relative.lower()}" data-ext="{extension}" data-size="{size}">
          <label class="select"><input type="checkbox" class="asset-check" value="{escaped_relative}" /> Select</label>
          <a class="preview" href="{escaped_relative}" target="_blank">{preview}</a>
          <div class="info">
            <strong title="{escaped_relative}">{name}</strong>
            <small>{escape(relative)}<br>{size:,} bytes</small>
          </div>
        </article>
        '''
    )

extension_counts = {
    extension: sum(path.suffix.lower().lstrip(".") == extension for path in files)
    for extension in ("svg", "png", "webp", "jpg", "jpeg", "xml")
}

chips = "".join(
    f'<button class="chip active" data-ext="{extension}">{extension.upper()} ({count})</button>'
    if count
    else ""
    for extension, count in extension_counts.items()
)

html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>fkisew Asset Preview</title>
  <style>
    :root {{ color-scheme: dark; --bg:#0d1117; --panel:#161b22; --line:#30363d; --text:#e6edf3; --muted:#9da7b3; --accent:#58a6ff; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--bg); color:var(--text); font:14px/1.4 system-ui,-apple-system,sans-serif; }}
    header {{ position:sticky; top:0; z-index:10; padding:16px 20px; border-bottom:1px solid var(--line); background:rgba(13,17,23,.96); backdrop-filter:blur(8px); }}
    h1 {{ margin:0 0 10px; font-size:20px; }}
    .toolbar {{ display:flex; flex-wrap:wrap; gap:8px; align-items:center; }}
    #search {{ width:min(420px,100%); padding:9px 12px; border:1px solid var(--line); border-radius:6px; background:var(--panel); color:var(--text); }}
    .chip, button {{ cursor:pointer; border:1px solid var(--line); border-radius:999px; background:var(--panel); color:var(--text); padding:7px 10px; }}
    .chip.active {{ border-color:var(--accent); color:#a9d1ff; }}
    #selected {{ color:var(--muted); margin-left:auto; }}
    #gallery {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(180px,1fr)); gap:12px; padding:16px 20px 40px; }}
    .card {{ min-width:0; border:1px solid var(--line); border-radius:8px; background:var(--panel); overflow:hidden; }}
    .card.hidden {{ display:none; }}
    .select {{ display:block; padding:7px 9px; border-bottom:1px solid var(--line); color:var(--muted); font-size:12px; }}
    .preview {{ height:150px; display:grid; place-items:center; background:#fff; background-image:linear-gradient(45deg,#ddd 25%,transparent 25%),linear-gradient(-45deg,#ddd 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#ddd 75%),linear-gradient(-45deg,transparent 75%,#ddd 75%); background-size:20px 20px; background-position:0 0,0 10px,10px -10px,-10px 0; }}
    .preview img {{ max-width:100%; max-height:150px; object-fit:contain; }}
    .xml-preview {{ width:100%; height:100%; display:grid; place-content:center; gap:8px; text-align:center; background:#1f242b; color:var(--text); }}
    .xml-preview a {{ color:var(--accent); }}
    .info {{ height:72px; padding:8px 9px; }}
    .info strong {{ display:block; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
    .info small {{ display:block; margin-top:4px; color:var(--muted); overflow-wrap:anywhere; }}
  </style>
</head>
<body>
  <header>
    <h1>fkisew Asset Preview <small>— {len(files)} files</small></h1>
    <div class="toolbar">
      <input id="search" type="search" placeholder="Search icon name or path, e.g. cash, arrow, dark..." />
      {chips}
      <button id="copy">Copy selected paths</button>
      <span id="selected">0 selected</span>
    </div>
  </header>
  <main id="gallery">
    {''.join(cards)}
  </main>
  <script>
    const search = document.querySelector('#search');
    const cards = [...document.querySelectorAll('.card')];
    const chips = [...document.querySelectorAll('.chip')];
    const checks = [...document.querySelectorAll('.asset-check')];
    const selected = document.querySelector('#selected');
    let types = new Set(chips.map(chip => chip.dataset.ext));

    function filterCards() {{
      const query = search.value.trim().toLowerCase();
      cards.forEach(card => {{
        const matchesText = !query || card.dataset.name.includes(query) || card.dataset.path.includes(query);
        const matchesType = types.has(card.dataset.ext);
        card.classList.toggle('hidden', !(matchesText && matchesType));
      }});
    }}

    chips.forEach(chip => chip.addEventListener('click', () => {{
      const ext = chip.dataset.ext;
      if (types.has(ext)) types.delete(ext); else types.add(ext);
      chip.classList.toggle('active', types.has(ext));
      filterCards();
    }}));
    search.addEventListener('input', filterCards);
    checks.forEach(check => check.addEventListener('change', () => {{
      const count = checks.filter(item => item.checked).length;
      selected.textContent = `${{count}} selected`;
    }}));
    document.querySelector('#copy').addEventListener('click', async () => {{
      const paths = checks.filter(item => item.checked).map(item => item.value);
      await navigator.clipboard.writeText(paths.join('\\n'));
      selected.textContent = paths.length ? `${{paths.length}} paths copied` : 'Nothing selected';
    }});
  </script>
</body>
</html>
'''

(ROOT / "asset-preview.html").write_text(html, encoding="utf-8")
print(f"Created {ROOT / 'asset-preview.html'} with {len(files)} assets")
