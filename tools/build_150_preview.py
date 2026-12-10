import os
import json

CONCEPTS_DIR = r"c:\Users\dharm\OneDrive\Desktop\claude projects\mahabharat-preproduction\world\concepts\concepts_150"
SCORES_FILE = os.path.join(CONCEPTS_DIR, "scores.json")
SCENES_FILE = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\scenes_150.json"
OUT_HTML = os.path.join(CONCEPTS_DIR, "preview.html")
WORKSPACE_HTML = r"c:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preview_150_concepts.html"

scores = json.load(open(SCORES_FILE, "r", encoding="utf-8"))
scenes = json.load(open(SCENES_FILE, "r", encoding="utf-8"))

# Build master items array for all 150 scenes
all_items = []
for sc in scenes:
    s_id = sc["id"]
    str_id = str(s_id)
    num = f"{s_id:03d}"
    world = sc["world"].replace("_", " ")
    title = sc.get("title", f"Scene {s_id}")
    desc = sc.get("scene_desc", "")
    prompt = sc.get("prompt", "")
    
    is_generated = str_id in scores and os.path.exists(os.path.join(CONCEPTS_DIR, f"concept_{num}.png"))
    if is_generated:
        val = scores[str_id]
        score = val.get("score", 0)
        rounds = val.get("rounds", 1)
        problems = val.get("problems", [])
        fix_prompt = val.get("fix_prompt", "")
        concept_img = f"concept_{num}.png"
        ref_img = f"refs/ref_{num}.jpeg"
        if score == 100:
            status = "PERFECT"
        elif score >= 90:
            status = "ELITE"
        elif score >= 80:
            status = "PASS"
        else:
            status = "REVISE"
    else:
        score = None
        rounds = None
        problems = []
        fix_prompt = ""
        concept_img = None
        ref_img = None
        status = "QUEUED"
        
    all_items.append({
        "id": num,
        "int_id": s_id,
        "title": title,
        "world": world,
        "desc": desc,
        "prompt": prompt,
        "is_generated": is_generated,
        "score": score,
        "rounds": rounds,
        "problems": problems,
        "fix_prompt": fix_prompt,
        "concept_img": concept_img,
        "ref_img": ref_img,
        "status": status
    })

data_json = json.dumps(all_items, ensure_ascii=False)

done_items = [x for x in all_items if x["is_generated"]]
total_done = len(done_items)
total_passing = len([x for x in done_items if (x["score"] or 0) >= 80])
total_elite = len([x for x in done_items if (x["score"] or 0) >= 90])
total_accepted = len([x for x in done_items if (x["score"] or 0) >= 68])
avg_score = sum((x["score"] or 0) for x in done_items) / max(total_done, 1)
pct_done = round(total_done / 150 * 100)
queued_count = 150 - total_done

world_names = []
for x in all_items:
    if x["world"] not in world_names:
        world_names.append(x["world"])
world_pills_html = "\n    ".join(
    f'<button class="pill" onclick="setFilter(\'{w}\')">{w} ({len([x for x in done_items if x["world"] == w])}/{len([x for x in all_items if x["world"] == w])})</button>'
    for w in world_names
)

def get_html(base_img_path=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>150 Mahabharat Concept Art Master Suite (Argon ≥80 Engine)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;900&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #09080e;
      --surface: #120f1b;
      --card-bg: #171324;
      --border: #29233b;
      --gold: #f5c542;
      --gold-glow: rgba(245, 197, 66, 0.28);
      --gold-dim: #997b2e;
      --text: #ede7f6;
      --text-muted: #958da5;
      --pass: #10b981;
      --elite: #8b5cf6;
      --perfect: #f59e0b;
      --revise: #f97316;
      --queued: #64748b;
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
      background: linear-gradient(180deg, #1b142c 0%, var(--bg) 100%);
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
      gap: 14px;
      align-items: center;
      flex-wrap: wrap;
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
      font-size: 10px;
      text-transform: uppercase;
      letter-spacing: 0.8px;
      color: var(--text-muted);
    }}

    /* CONTROLS */
    .controls-bar {{
      padding: 18px 48px;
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
      color: #09080e;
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
    }}

    .btn:hover {{
      border-color: var(--gold);
      color: var(--gold);
    }}

    /* GRID */
    .grid-container {{
      max-width: 1750px;
      margin: 0 auto;
      padding: 32px 48px;
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(480px, 1fr));
      gap: 32px;
    }}

    .grid-container.single-mode {{
      grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
    }}

    /* CARD */
    .card {{
      background: var(--card-bg);
      border: 1px solid var(--border);
      border-radius: 12px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      transition: transform 0.2s, border-color 0.2s, box-shadow 0.2s;
    }}

    .card:hover {{
      border-color: rgba(245, 197, 66, 0.45);
      box-shadow: 0 10px 30px rgba(0,0,0,0.6);
      transform: translateY(-2px);
    }}

    .card.queued {{
      opacity: 0.65;
      border-style: dashed;
    }}

    .card-header {{
      padding: 14px 18px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: rgba(0,0,0,0.3);
      border-bottom: 1px solid var(--border);
    }}

    .card-title-group {{
      display: flex;
      flex-direction: column;
      gap: 2px;
    }}

    .card-num {{
      font-size: 11px;
      color: var(--gold-dim);
      font-weight: 700;
      letter-spacing: 1px;
      text-transform: uppercase;
    }}

    .card-title {{
      font-family: 'Cinzel', serif;
      font-size: 15px;
      font-weight: 700;
      color: #fff;
    }}

    /* BADGES */
    .badge {{
      padding: 4px 10px;
      border-radius: 6px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.6px;
    }}

    .badge-perfect {{
      background: rgba(245, 197, 66, 0.25);
      color: #facc15;
      border: 1px solid #facc15;
      box-shadow: 0 0 12px var(--gold-glow);
    }}

    .badge-elite {{
      background: rgba(139, 92, 246, 0.25);
      color: #c084fc;
      border: 1px solid #a855f7;
    }}

    .badge-pass {{
      background: rgba(16, 185, 129, 0.2);
      color: #34d399;
      border: 1px solid #10b981;
    }}

    .badge-revise {{
      background: rgba(249, 115, 22, 0.2);
      color: #fb923c;
      border: 1px solid #f97316;
    }}

    .badge-queued {{
      background: rgba(100, 116, 139, 0.2);
      color: #94a3b8;
      border: 1px solid #64748b;
    }}

    /* IMAGES */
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
      height: 280px;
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

    .placeholder-pane {{
      height: 180px;
      background: #0f0c18;
      display: flex;
      flex-direction: column;
      justify-content: center;
      align-items: center;
      color: var(--text-muted);
      font-size: 13px;
      gap: 8px;
    }}

    /* CARD BODY */
    .card-body {{
      padding: 16px 18px;
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 10px;
      font-size: 13px;
    }}

    .desc-text {{
      color: #d1c9db;
      font-size: 12px;
      line-height: 1.5;
    }}

    .meta-row {{
      display: flex;
      justify-content: space-between;
      color: var(--text-muted);
      font-size: 11px;
      border-bottom: 1px solid rgba(255,255,255,0.05);
      padding-bottom: 6px;
    }}

    .problems-box {{
      background: rgba(0,0,0,0.25);
      border-left: 3px solid var(--revise);
      padding: 8px 12px;
      border-radius: 0 6px 6px 0;
      color: #d1c9db;
      font-size: 11px;
    }}

    .problems-box ul {{
      margin-left: 14px;
      margin-top: 4px;
    }}

    .prompt-box {{
      background: rgba(255,255,255,0.03);
      padding: 8px 12px;
      border-radius: 6px;
      font-size: 11px;
      color: var(--text-muted);
      font-family: monospace;
      max-height: 60px;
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
      <h1>Mahabharat 150 Concepts Master Suite</h1>
      <p>10 Epic Worlds &middot; Multi-Agent Swarm &middot; {total_done} / 150 Delivered</p>
    </div>
    <div class="stats-bar">
      <div class="stat-pill">
        <div class="stat-val">{total_done} / 150</div>
        <div class="stat-lbl">Completed ({pct_done}%)</div>
      </div>
      <div class="stat-pill">
        <div class="stat-val">{total_accepted} / {total_done}</div>
        <div class="stat-lbl">Accepted (&ge;68)</div>
      </div>
      <div class="stat-pill">
        <div class="stat-val">{total_passing} / {total_done}</div>
        <div class="stat-lbl">Canon Pass (&ge;80)</div>
      </div>
      <div class="stat-pill">
        <div class="stat-val">{avg_score:.1f}</div>
        <div class="stat-lbl">Fleet Avg</div>
      </div>
      <div class="stat-pill">
        <div class="stat-val" style="color:#facc15;">100</div>
        <div class="stat-lbl">Peak (Arjuna & Krishna)</div>
      </div>
    </div>
  </div>
</header>

<div class="controls-bar">
  <div class="filter-pills" id="filters">
    <button class="pill active" onclick="setFilter('completed')">Delivered Paintings ({total_done})</button>
    <button class="pill" onclick="setFilter('pass')">Canon Pass &ge; 80 ({total_passing})</button>
    <button class="pill" onclick="setFilter('elite')">Elite &ge; 90 ({total_elite})</button>
    {world_pills_html}
    <button class="pill" onclick="setFilter('all150')">Full 150 Roadmap</button>
  </div>
  <div class="view-modes">
    <button class="btn" onclick="toggleLayout('side')">Side-by-Side</button>
    <button class="btn" onclick="toggleLayout('single')">Single View</button>
  </div>
</div>

<div class="grid-container" id="cardsGrid"></div>

<div class="modal" id="imgModal" onclick="closeModal()">
  <span class="modal-close">&times;</span>
  <img id="modalImg" src="">
</div>

<script>
const items = {data_json};
let currentFilter = 'completed';
let currentLayout = 'side';
const baseImgPath = '{base_img_path}';

function renderCards() {{
  const container = document.getElementById('cardsGrid');
  container.innerHTML = '';
  
  const filtered = items.filter(it => {{
    if (currentFilter === 'completed') return it.is_generated;
    if (currentFilter === 'pass') return it.is_generated && it.score >= 80;
    if (currentFilter === 'elite') return it.is_generated && it.score >= 90;
    if (currentFilter === 'all150') return true;
    return it.world.toLowerCase() === currentFilter.toLowerCase();
  }});

  filtered.forEach(it => {{
    const card = document.createElement('div');
    card.className = 'card' + (it.is_generated ? '' : ' queued');
    
    let badgeClass = 'badge-queued';
    let badgeText = 'QUEUED';
    if (it.status === 'PERFECT') {{ badgeClass = 'badge-perfect'; badgeText = '100 / 100 MASTERPIECE'; }}
    else if (it.status === 'ELITE') {{ badgeClass = 'badge-elite'; badgeText = it.score + ' / 100 ELITE PASS'; }}
    else if (it.status === 'PASS') {{ badgeClass = 'badge-pass'; badgeText = it.score + ' / 100 CANON PASS'; }}
    else if (it.status === 'REVISE') {{ badgeClass = 'badge-revise'; badgeText = it.score + ' / 100 (REVISE)'; }}

    let imageContent = '';
    if (it.is_generated) {{
      const cImg = baseImgPath + it.concept_img;
      const rImg = baseImgPath + it.ref_img;
      if (currentLayout === 'side') {{
        imageContent = `
          <div class="image-box">
            <div class="image-pane" onclick="openModal('${{rImg}}')">
              <span class="image-tag">Style Reference</span>
              <img src="${{rImg}}" alt="Ref ${{it.id}}" loading="lazy" onerror="this.src='${{cImg}}'">
            </div>
            <div class="image-pane" onclick="openModal('${{cImg}}')">
              <span class="image-tag" style="color:var(--gold);">Concept Painting</span>
              <img src="${{cImg}}" alt="Concept ${{it.id}}" loading="lazy">
            </div>
          </div>
        `;
      }} else {{
        imageContent = `
          <div class="image-box">
            <div class="image-pane" onclick="openModal('${{cImg}}')">
              <span class="image-tag" style="color:var(--gold);">${{it.world}}</span>
              <img src="${{cImg}}" alt="Concept ${{it.id}}" loading="lazy">
            </div>
          </div>
        `;
      }}
    }} else {{
      imageContent = `
        <div class="placeholder-pane">
          <div style="font-size:24px;">⏳</div>
          <div>Queued for Generation (${{it.world}})</div>
          <div style="font-size:11px;color:var(--text-muted);">Scene #${{it.id}} ready in scenes_150.json</div>
        </div>
      `;
    }}

    const problemsList = (it.problems || []).map(p => `<li>${{p}}</li>`).join('');

    card.innerHTML = `
      <div class="card-header">
        <div class="card-title-group">
          <span class="card-num">#${{it.id}} &middot; ${{it.world}}</span>
          <div class="card-title">${{it.title}}</div>
        </div>
        <span class="badge ${{badgeClass}}">${{badgeText}}</span>
      </div>
      ${{imageContent}}
      <div class="card-body">
        <div class="desc-text">${{it.desc}}</div>
        ${{it.is_generated ? `
          <div class="meta-row">
            <span>Argon Score: <strong>${{it.score}}/100</strong></span>
            <span>Rounds Used: <strong>${{it.rounds}}</strong></span>
          </div>
        ` : ''}}
        ${{it.problems && it.problems.length ? `
          <div class="problems-box">
            <strong>Gemini 4 Argon Audit:</strong>
            <ul>${{problemsList}}</ul>
          </div>
        ` : ''}}
        <div class="prompt-box" title="Prompt">
          ${{it.prompt}}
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

# 1. Write preview.html in concepts_150
html_local = get_html(base_img_path="")
with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_local)
print("Generated local preview at:", OUT_HTML)

# 2. Write workspace preview with file:/// paths
abs_prefix = "file:///c:/Users/dharm/OneDrive/Desktop/claude%20projects/mahabharat-preproduction/world/concepts/concepts_150/"
html_ws = get_html(base_img_path=abs_prefix)
with open(WORKSPACE_HTML, "w", encoding="utf-8") as f:
    f.write(html_ws)
print("Generated workspace preview at:", WORKSPACE_HTML)
