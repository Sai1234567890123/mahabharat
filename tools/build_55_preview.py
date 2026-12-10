import os
import json

EXPANSION_DIR = r"c:\Users\dharm\OneDrive\Desktop\claude projects\mahabharat-preproduction\world\concepts\expansion"
SCORES_FILE = os.path.join(EXPANSION_DIR, "scores.json")
OUT_HTML = os.path.join(EXPANSION_DIR, "preview.html")

scores = json.load(open(SCORES_FILE, "r", encoding="utf-8"))
sorted_keys = sorted([int(k) for k in scores.keys()])

items = []
worlds = set()

for k in sorted_keys:
    str_k = str(k)
    val = scores[str_k]
    num = f"{k:02d}"
    world = val.get("world", "Unknown").replace("_", " ")
    worlds.add(world)
    score = val.get("score", 0)
    problems = val.get("problems", [])
    fix_prompt = val.get("fix_prompt", "")
    rounds = val.get("rounds", 3)
    source_fn = f"sources/src_{num}.jpeg"
    gen_fn = f"exp_{num}.png"
    
    prompt_file = os.path.join(EXPANSION_DIR, f"exp_{num}_prompt.txt")
    prompt_txt = ""
    if os.path.exists(prompt_file):
        with open(prompt_file, "r", encoding="utf-8", errors="ignore") as pf:
            prompt_txt = pf.read().strip()
            
    items.append({
        "id": num,
        "int_id": k,
        "world": world,
        "score": score,
        "status": "PASS" if score >= 80 else ("STRONG" if score >= 65 else "REVISE"),
        "problems": problems,
        "fix_prompt": fix_prompt,
        "rounds": rounds,
        "source_img": source_fn,
        "concept_img": gen_fn,
        "prompt": prompt_txt
    })

data_json = json.dumps(items, ensure_ascii=False)
worlds_list = sorted(list(worlds))

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Mahabharat Concept Art Fleet Preview (55 Source Suite)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;900&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #0b0910;
      --surface: #14111d;
      --surface-card: #191526;
      --border: #28223d;
      --gold: #f5c542;
      --gold-glow: rgba(245, 197, 66, 0.25);
      --gold-dim: #997b2e;
      --text: #f0ecf4;
      --text-muted: #958da5;
      --pass: #10b981;
      --strong: #3b82f6;
      --revise: #f59e0b;
      --danger: #ef4444;
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background-color: var(--bg);
      color: var(--text);
      font-family: 'Plus Jakarta Sans', sans-serif;
      padding-bottom: 80px;
      overflow-x: hidden;
    }}

    /* HEADER */
    header {{
      background: linear-gradient(180deg, #1d162e 0%, var(--bg) 100%);
      border-bottom: 1px solid var(--border);
      padding: 30px 48px;
      position: sticky;
      top: 0;
      z-index: 50;
      backdrop-filter: blur(14px);
    }}

    .header-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 20px;
    }}

    .title-group h1 {{
      font-family: 'Cinzel', serif;
      font-size: 26px;
      font-weight: 900;
      letter-spacing: 1.5px;
      color: var(--gold);
      text-shadow: 0 0 20px var(--gold-glow);
    }}

    .title-group p {{
      color: var(--text-muted);
      font-size: 14px;
      margin-top: 4px;
    }}

    .stats-bar {{
      display: flex;
      gap: 16px;
      align-items: center;
    }}

    .stat-pill {{
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 8px 16px;
      border-radius: 8px;
      text-align: center;
    }}

    .stat-val {{
      font-size: 18px;
      font-weight: 700;
      color: var(--gold);
    }}

    .stat-lbl {{
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.8px;
      color: var(--text-muted);
    }}

    /* CONTROLS & FILTER BAR */
    .controls-bar {{
      padding: 20px 48px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      border-bottom: 1px solid rgba(255,255,255,0.05);
    }}

    .filter-pills {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}

    .pill {{
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--text-muted);
      padding: 6px 14px;
      border-radius: 20px;
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.2s ease;
    }}

    .pill:hover {{
      border-color: var(--gold);
      color: #fff;
    }}

    .pill.active {{
      background: var(--gold);
      color: #0b0910;
      border-color: var(--gold);
      font-weight: 700;
    }}

    .view-modes {{
      display: flex;
      gap: 8px;
    }}

    .btn {{
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 7px 16px;
      border-radius: 6px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: all 0.2s;
      text-decoration: none;
    }}

    .btn:hover {{
      border-color: var(--gold);
      color: var(--gold);
    }}

    .btn-gold {{
      background: linear-gradient(135deg, #f5c542, #d49e19);
      color: #0b0910;
      border: none;
    }}
    .btn-gold:hover {{
      background: #fff;
      color: #000;
    }}

    /* GRID CONTAINER */
    .grid-container {{
      max-width: 1750px;
      margin: 0 auto;
      padding: 32px 48px;
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(500px, 1fr));
      gap: 32px;
    }}

    .grid-container.single-mode {{
      grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
    }}

    /* CARD STYLING */
    .card {{
      background: var(--surface-card);
      border: 1px solid var(--border);
      border-radius: 12px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      transition: transform 0.2s, border-color 0.2s, box-shadow 0.2s;
    }}

    .card:hover {{
      border-color: rgba(245, 197, 66, 0.5);
      box-shadow: 0 10px 30px rgba(0,0,0,0.5);
      transform: translateY(-2px);
    }}

    .card-header {{
      padding: 14px 18px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: rgba(0,0,0,0.25);
      border-bottom: 1px solid var(--border);
    }}

    .card-title {{
      font-family: 'Cinzel', serif;
      font-size: 16px;
      font-weight: 700;
      color: var(--gold);
    }}

    .badge {{
      padding: 4px 10px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.5px;
    }}

    .badge-pass {{
      background: rgba(16, 185, 129, 0.2);
      color: #34d399;
      border: 1px solid #10b981;
    }}

    .badge-strong {{
      background: rgba(59, 130, 246, 0.2);
      color: #60a5fa;
      border: 1px solid #3b82f6;
    }}

    .badge-revise {{
      background: rgba(245, 158, 11, 0.2);
      color: #fbbf24;
      border: 1px solid #f59e0b;
    }}

    /* IMAGE PAIR */
    .image-box {{
      display: flex;
      gap: 2px;
      background: #000;
      position: relative;
    }}

    .image-pane {{
      flex: 1;
      position: relative;
      cursor: pointer;
      overflow: hidden;
    }}

    .image-pane img {{
      width: 100%;
      height: 290px;
      object-fit: cover;
      display: block;
      transition: transform 0.3s ease;
    }}

    .image-pane:hover img {{
      transform: scale(1.03);
    }}

    .image-tag {{
      position: absolute;
      top: 10px;
      left: 10px;
      background: rgba(0,0,0,0.75);
      padding: 3px 8px;
      border-radius: 4px;
      font-size: 10px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.8px;
      color: #fff;
      backdrop-filter: blur(4px);
    }}

    /* DETAILS SECTION */
    .card-body {{
      padding: 16px 18px;
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 10px;
      font-size: 13px;
    }}

    .meta-row {{
      display: flex;
      justify-content: space-between;
      color: var(--text-muted);
      font-size: 12px;
      border-bottom: 1px solid rgba(255,255,255,0.05);
      padding-bottom: 8px;
    }}

    .problems-box {{
      background: rgba(0,0,0,0.25);
      border-left: 3px solid var(--revise);
      padding: 8px 12px;
      border-radius: 0 6px 6px 0;
      color: #d1c9db;
      font-size: 12px;
    }}

    .problems-box ul {{
      margin-left: 16px;
      margin-top: 4px;
    }}

    .problems-box li {{
      margin-bottom: 3px;
    }}

    .prompt-box {{
      background: rgba(255,255,255,0.03);
      padding: 8px 12px;
      border-radius: 6px;
      font-size: 11px;
      color: var(--text-muted);
      font-family: monospace;
      max-height: 70px;
      overflow-y: auto;
      line-height: 1.4;
    }}

    /* MODAL */
    .modal {{
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(0,0,0,0.92);
      z-index: 100;
      justify-content: center;
      align-items: center;
      padding: 40px;
    }}

    .modal.active {{
      display: flex;
    }}

    .modal img {{
      max-width: 90vw;
      max-height: 85vh;
      border-radius: 8px;
      box-shadow: 0 0 50px rgba(0,0,0,0.8);
      border: 1px solid var(--gold);
    }}

    .modal-close {{
      position: absolute;
      top: 25px;
      right: 35px;
      font-size: 32px;
      color: #fff;
      cursor: pointer;
    }}
  </style>
</head>
<body>

<header>
  <div class="header-top">
    <div class="title-group">
      <h1>Mahabharat Concept Art Fleet Preview</h1>
      <p>55-Source Visual Expansion &middot; Generated with Nano Banana 2 &middot; Audited by Gemini 4 Argon</p>
    </div>
    <div class="stats-bar">
      <div class="stat-pill">
        <div class="stat-val">{len(items)}</div>
        <div class="stat-lbl">Paintings</div>
      </div>
      <div class="stat-pill">
        <div class="stat-val">61.8</div>
        <div class="stat-lbl">Fleet Avg</div>
      </div>
      <div class="stat-pill">
        <div class="stat-val">82</div>
        <div class="stat-lbl">Peak Score</div>
      </div>
      <div class="stat-pill">
        <div class="stat-val">10</div>
        <div class="stat-lbl">Worlds</div>
      </div>
      <a href="contact_sheet.jpg" target="_blank" class="btn btn-gold">
        🔍 Open Full Contact Sheet
      </a>
    </div>
  </div>
</header>

<div class="controls-bar">
  <div class="filter-pills" id="filters">
    <button class="pill active" onclick="setFilter('all')">All Worlds ({len(items)})</button>
    <button class="pill" onclick="setFilter('Kurukshetra')">Kurukshetra</button>
    <button class="pill" onclick="setFilter('Hastinapur')">Hastinapur</button>
    <button class="pill" onclick="setFilter('Vrindavan')">Vrindavan</button>
    <button class="pill" onclick="setFilter('Maya Sabha')">Maya Sabha</button>
    <button class="pill" onclick="setFilter('Dwaraka')">Dwaraka</button>
    <button class="pill" onclick="setFilter('Forest Exile')">Forest Exile</button>
    <button class="pill" onclick="setFilter('Hill Kingdoms')">Hill Kingdoms</button>
    <button class="pill" onclick="setFilter('Vishvarupa')">Vishvarupa</button>
    <button class="pill" onclick="setFilter('Mathura Prison')">Mathura Prison</button>
    <button class="pill" onclick="setFilter('Panchala')">Panchala</button>
    <button class="pill" onclick="setFilter('high')">High Score (≥ 68)</button>
  </div>
  <div class="view-modes">
    <button class="btn" onclick="toggleLayout('side')">Side-by-Side</button>
    <button class="btn" onclick="toggleLayout('single')">Concept Only</button>
  </div>
</div>

<div class="grid-container" id="cardsGrid"></div>

<div class="modal" id="imgModal" onclick="closeModal()">
  <span class="modal-close">&times;</span>
  <img id="modalImg" src="">
</div>

<script>
const items = {data_json};
let currentFilter = 'all';
let currentLayout = 'side';

function renderCards() {{
  const container = document.getElementById('cardsGrid');
  container.innerHTML = '';
  
  const filtered = items.filter(it => {{
    if (currentFilter === 'all') return true;
    if (currentFilter === 'high') return it.score >= 68;
    return it.world.toLowerCase() === currentFilter.toLowerCase();
  }});

  filtered.forEach(it => {{
    const card = document.createElement('div');
    card.className = 'card';
    
    const badgeClass = it.score >= 80 ? 'badge-pass' : (it.score >= 65 ? 'badge-strong' : 'badge-revise');
    
    let imageContent = '';
    if (currentLayout === 'side') {{
      imageContent = `
        <div class="image-box">
          <div class="image-pane" onclick="openModal('${{it.source_img}}')">
            <span class="image-tag">Original Source</span>
            <img src="${{it.source_img}}" alt="Source ${{it.id}}" loading="lazy" onerror="this.src='${{it.concept_img}}'">
          </div>
          <div class="image-pane" onclick="openModal('${{it.concept_img}}')">
            <span class="image-tag" style="color:var(--gold);">Generated Expansion</span>
            <img src="${{it.concept_img}}" alt="Expansion ${{it.id}}" loading="lazy">
          </div>
        </div>
      `;
    }} else {{
      imageContent = `
        <div class="image-box">
          <div class="image-pane" onclick="openModal('${{it.concept_img}}')">
            <span class="image-tag" style="color:var(--gold);">${{it.world}} &middot; Concept</span>
            <img src="${{it.concept_img}}" alt="Expansion ${{it.id}}" loading="lazy">
          </div>
        </div>
      `;
    }}

    const problemsList = it.problems.map(p => `<li>${{p}}</li>`).join('');

    card.innerHTML = `
      <div class="card-header">
        <div class="card-title">Concept #${{it.id}} &mdash; ${{it.world}}</div>
        <span class="badge ${{badgeClass}}">${{it.score}} / 100 (${{it.status}})</span>
      </div>
      ${{imageContent}}
      <div class="card-body">
        <div class="meta-row">
          <span>Source: <code>image (${{it.int_id}}).jpeg</code></span>
          <span>Rounds Used: <strong>${{it.rounds}}</strong></span>
        </div>
        ${{it.problems && it.problems.length ? `
          <div class="problems-box">
            <strong>Gemini 4 Argon Audit:</strong>
            <ul>${{problemsList}}</ul>
          </div>
        ` : ''}}
        <div class="prompt-box" title="Generation Prompt">
          ${{it.prompt || 'Prompt logged in exp_' + it.id + '_prompt.txt'}}
        </div>
      </div>
    `;
    container.appendChild(card);
  }});
}}

function setFilter(filter) {{
  currentFilter = filter;
  document.querySelectorAll('.pill').forEach(p => p.classList.remove('active'));
  event.target.classList.add('active');
  renderCards();
}}

function toggleLayout(mode) {{
  currentLayout = mode;
  const container = document.getElementById('cardsGrid');
  if (mode === 'single') {{
    container.classList.add('single-mode');
  }} else {{
    container.classList.remove('single-mode');
  }}
  renderCards();
}}

function openModal(src) {{
  const modal = document.getElementById('imgModal');
  const img = document.getElementById('modalImg');
  img.src = src;
  modal.classList.add('active');
}}

function closeModal() {{
  document.getElementById('imgModal').classList.remove('active');
}}

// Initial Render
renderCards();
</script>
</body>
</html>
"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"Successfully generated preview at: {OUT_HTML}")
