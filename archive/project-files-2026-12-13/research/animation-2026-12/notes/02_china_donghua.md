# 02 — How Chinese donghua is made (Soul Land case + features + AI), researched 2026-12-05

Scope: weekly 3D donghua (Soul Land / Xuanji), web-series studios, feature pipelines (Ne Zha 2, Light Chaser), Black Myth: Wukong chapter animation, 2D donghua, and AI "漫剧" (AI comic dramas) in 2025-2026.
Honesty note: only facts from the 15 fetched pages are stated as fact. Items from search-result titles only are marked **[search-title only]**. Estimates are marked **[EST]**. Many numbers people want (cost per minute of Soul Land, Soul Land team size, mocap vendor) were **not found in any primary source**; this is stated where it applies.

---

## 1. Key findings

### Soul Land / Xuanji (玄机科技) and the weekly-series model
- Soul Land (斗罗大陆) premiered January 2018 on Tencent Video and, after season 1, switched to an "annual" model (年番: new episodes every week all year), which the article calls unprecedented for Chinese animation. It kept a near-weekly pace even through 2020. It passed 20 billion views by 2020-08-16 ([The Paper](https://m.thepaper.cn/baijiahao_10309399)).
- **How weekly delivery was kept up:** Tencent Video's in-house, producer-led studio system (since 2017) paired with outside studios; Xuanji ran **A/B teams (AB组)** with planned working hours; and Xuanji added **real-time rendering**, which it had been developing since 2016 and which "noticeably improved efficiency" ([The Paper](https://m.thepaper.cn/baijiahao_10309399)). No engine is named (not confirmed as UE).
- **Xuanji's IPO filing (Beijing Stock Exchange, 2026)** is the best hard data:
  - Revenue was RMB 262M (2023), 317M (2024) and 402M (2025).
  - Net profit was RMB 40.9M, 68.2M and 123M.
  - Main-business gross margin was 54.91% in 2025.
  - Tencent owns 18.98% of Xuanji and supplied 76.65% → 56.05% → 50.62% of revenue.
  - The top five customers were about 93-97% of revenue.
  - Commissioned production ("digital content production services") was 95.09% of revenue in 2025 ([10jqka](https://news.10jqka.com.cn/20260529/c677091243.shtml); [The Paper](https://m.thepaper.cn/newsDetail_forward_34348986)).
  - In practice Xuanji works as a contract "factory" for the platforms. Revenue from its own IP fell from RMB 97.8M (2022) to 11.41M (2025). Qin's Moon S6 was contracted in 2013 and is still undelivered.
- **Headcount:** Xuanji has 803 staff in total. The IPO plan adds 395 production and support staff. R&D headcount fell from 119 (2024) to 96 (2025) to 93 (H1 2026) ([10jqka 2026-09-17](https://news.10jqka.com.cn/20260917/c680022645.shtml)).
- **Outsourcing is structural:**
  - The top five service suppliers took 81.87% of procurement.
  - One 3D-animation subcontractor, Shanghai Lingyu, had **4 insured staff** and billed RMB 4.12M in 2025 (18% of procurement). That is more than RMB 1M of service per head.
  - Another supplier listed 0 insured staff.
  - Some supplier staff work on site at Xuanji, which the company calls "industry practice" and says matches 原力 (Original Force).
  - (All from [10jqka 2026-09-17](https://news.10jqka.com.cn/20260917/c680022645.shtml).)
  - Reading: small freelance or shell teams do the bulk animation and are paid per piece **[EST/interpretation]**.
- **Cost per minute or per episode for Soul Land was not disclosed** in any source I read, including the IPO coverage. Do not quote a number.
- **Xuanji on AI (filing):** AIGC and text-to-video are "exploratory, limited use". They "cannot yet replace" existing methods but can supplement them to cut costs ([The Paper](https://m.thepaper.cn/newsDetail_forward_34348986)).

### Other web-series studios and the market
- **2024 market snapshot** ([Huxiu 2025 trend report](https://www.huxiu.com/article/4030846.html)):
  - About 140+ domestic series aired.
  - Output was **over 60% 3D and about 30% 2D**.
  - Average production cycle was **about 18 months**.
  - Episode counts per season grew from 13-15 to 23-26.
  - 66 production companies were active (down from 80+ in 2023).
  - **15 studios made more than 50% of output.**
  - Tencent Video commissioned 35 titles and Bilibili 34 (down from 44).
  - "3渲2" (3D rendered to look 2D) no longer has a cost edge over plain 3D.
  - The audience still reads AI as "cheap + low quality".
- **36kr 2025 studio ranking** ([36kr](https://www.36kr.com/p/3251061123506439)):
  - 57 studios produced more than 80% of web-anime minutes from Jan 2021 to Mar 2025.
  - Tier-1 studios include Xuanji (Soul Land, Tales of Herding Gods, Swallowed Star), 万维猫 Wanweimao (A Mortal's Journey / 凡人修仙传; director 王裕仁) and 福煦 Foch (Perfect World, Quanzhi Fashi).
  - Tier-2 studios include 原力 Original Force (Martial God Asura, also credited on A Mortal's Journey), 若鸿, 索以 and 中影年年.
  - About 70 more studios and "countless" outsourcing shops are not listed.
- **A Mortal's Journey (凡人修仙传) production facts** — secondary, consumer-tech blog ([SMZDM](https://post.smzdm.com/p/al3qnzk8/)):
  - **66-camera optical mocap stage.** Male actors performed female leads' fights, physical props were used for hit reactions, and **camera and blocking were decided live during capture**.
  - Moved from **UE4 to UE5** (Nanite, Lumen) and paused updates for about six months during the upgrade.
  - Crowd battles have thousands of agents.
  - Backgrounds were photogrammetry-scanned on location (Karamay and Libo).
  - The ep 170 final render took **147 h total**, with a max of 28 min per frame. The blog calls this about 5.3x a typical domestic production.
  - The author says no AI motion templates were used for fights.
  - Original Force's gross margin on this kind of business is under 30% ([The Paper](https://m.thepaper.cn/newsDetail_forward_34348986)).
- **Industry history** ([The Paper, industrialization series](https://m.thepaper.cn/newsDetail_forward_27221022)):
  - More than 95% of domestic series are made on computers.
  - Many studios started as game or VFX CG houses, so workflows differ between them.
  - Ne Zha (2019) used about 1,600 people from 20+ teams.

### Feature pipelines
- **Ne Zha 2 (2025):**
  - Over 4,000 people in **138 companies/teams**. Nearly half had fewer than 20 employees, and all but about 20 were in Chengdu.
  - **2,400+ shots, of which 1,900+ are FX shots.**
  - 5-year production.
  - Rayvision cloud rendering cut a complex 3-second shot from more than 400 days of compute to under 24 h.
  - One 3-second shot took Hongli Animation about 1.5 years.
  - (All from [OurChinaStory](https://www.ourchinastory.com/en/14344/Ne-Zha-2%EF%BD%9CHow-difficult-is-it-to-produce-Ne-Zha-2).)
- **Ne Zha 2 shot grading and iteration** ([ifeng](https://news.ifeng.com/c/8gYUoKhbjrJ)):
  - FX difficulty was graded in **five tiers, S/A/B/C/D**. The first film's fire-lotus scene was a B; the sequel has 30+ S-tier shots.
  - A simulated dismemberment shot was rejected as "chaotic". It was redone with **hand-controlled fragment paths, tear shapes and timing in 3D**, i.e. art-directed FX beat raw sim.
  - The 30-second Ao Bing vs Ao Shun fight took six months and a dozen-plus rejected versions.
  - The storyboard for a 1-minute battle took six months.
  - **The director acted out about 70% of shots as reference for animators.**
  - A Chengdu partner (可可豆 Coco Cartoon) expected a 3-month engagement and stayed about 2 years.
  - Script took 2+ years and post about 3 years.
- **Light Chaser (追光):**
  - About 300 staff, mostly under 30 ([AWN](https://www.awn.com/animationworld/new-gods-yang-jian-fuses-ancient-chinese-folklore-steampunk-cg)).
  - In New Gods: Yang Jian, multi-layer robes (up to 8 layers) stuck together in cloth sim. Animators studied dancers on the ground and translated that motion into mid-air movement (same source).
  - Yang Jian rendering used about **360M core-hours** in total, 158M of them on Alibaba Cloud.
  - **Average 17 h per frame.**
  - Cloud nodes scaled from 0 to 2,000 per sequence difficulty ([DoNews](https://www.donews.com/news/detail/1/3228143.html)).
  - Software is not named in the fetched sources.

### Black Myth: Wukong chapter animations (2D and 3D shorts by outside studios)
- The final chapter short **《未尽》 (Unfinished)** was made by Wolf Smoke (狼烟动画) **plus 3 other companies** ([QQ News interview](https://news.qq.com/rain/a/20240921A04PEB00)):
  - About 6 minutes, hand-drawn 2D.
  - **85 shots**, 20+ characters, about 30 model sheets, 30-40 settings.
  - Commissioned May 2023; production took more than a year.
  - **Storyboard took 3-4 months over 6 versions.**
  - Only 60-70% of planned details made the final cut.
  - The story was cut to fit one piece of music (《云宫迅音》).
  - Wolf Smoke's **core team is 3 people**. It keeps design and key animation in house and outsources in-betweening ("mass production").
  - There are six chapter shorts in total, by different studios.
- Search titles also show that the in-game cinematics used kung-fu-master mocap performers and UE5 ([People's Daily](https://en.people.cn/n3/2024/0827/c90000-20210630.html), [Unreal Engine interview](https://www.unrealengine.com/ja/developer-interviews/black-myth-wukong-wows-with-ue5-early-access-visuals)) **[search-title only]**.

### 2D donghua
- Link Click (Haoliners / 李豪凌) and Scissor Seven (何小疯, Wolf Smoke-adjacent interviews on [ACAS](https://acas.world/?p=2313) and [AWN Wolf Smoke](https://awn.com/animationworld/wolf-smoke-studio-and-state-chinese-animation)) are covered only by **search titles**. I did not fetch them, so there are no verified numbers. The task brief's "Xiaoming Taiji / Wang Zhi" could not be confirmed.

### AI in Chinese animation, 2025-2026
- **"AI漫剧" (AI comic/animated micro-dramas) is now a mass format:**
  - 19,000+ active titles, and 4,000+ promoted in one month.
  - A paid title with 10M views nets about RMB 200-300k.
  - Kuaishou's animated-comic channel took in more than RMB 4M per day in ads.
  - Soochow Securities estimates AI raises efficiency 50-80%, with per-minute cost falling from RMB 2,000-5,000 to **RMB 1,000-2,500**.
  - Producers say AI "cannot replicate subtle facial expressions".
  - (All from [Jiemian EN, c. Nov 2025](https://en.jiemian.com/article/13650653.html).)
- **Commercial AI 漫剧 price tiers in 2026** ([Sohu](https://m.sohu.com/a/1081773113_120949282)):
  - Entry: **RMB 650-1,200/min**, with 0.5-1 h of human work per minute.
  - Advanced: 1,200-2,000/min, with 2-4 h per minute, a fine-tuned model and character LoRA.
  - Professional: **2,000-3,000/min**, with **6-10 h of human work per finished minute**, original designs, multi-model pipeline and 3-5 versions per shot.
  - Turnaround is 3-12 working days per minute.
- **Platform pressure:**
  - Hongguo (ByteDance) reached 168M DAU in July 2026, more than Tencent Video, iQiyi, Youku and MGTV combined.
  - On 2026-10-13, **8 of Hongguo's top-10 titles were AI-labelled**.
  - Commentators say AI drama is a "dimensionality-reduction strike" on slow-updating 3D donghua studios ([The Paper](https://m.thepaper.cn/newsDetail_forward_34348986)).
- Reports that **"95% of new microdramas in Q1 2026 were AI-made"** and of an "AI took over in 90 days" cover story (Caixin) were seen only in search titles ([Caixin](https://www.caixinglobal.com/2026-06-01/cover-story-how-ai-took-over-chinas-micro-drama-industry-in-90-days-102449814.html), [SCMP on Seedance](https://www.scmp.com/tech/tech-trends/article/3362333/how-bytedances-seedance-model-empowers-chinas-nascent-ai-comic-drama-industry)) **[search-title only]**.

---

## 2. Pipeline table (typical Chinese 3D web donghua, synthesized)
Synthesized from the sources above. Team sizes and times are **[EST]** unless cited.

| Step | What | Team | Tool | Time |
|---|---|---|---|---|
| Platform greenlight / IP | Platform (Tencent/Bilibili) commissions an adaptation of a web novel. The studio is a contractor. | Platform producer + studio exec | — | Series average about 18 months of production ([Huxiu](https://www.huxiu.com/article/4030846.html)) |
| Script & storyboard | Episode scripts; storyboards are the slowest creative step at feature level (6 months for a 1-minute fight in Ne Zha 2; 6 versions for the Wukong short) | Director + 1-3 board artists [EST] | 2D boards / animatic | Weeks per episode [EST] |
| Asset build | Characters, sets and props; **reused across 50-100+ episodes and seasons** | In-house asset team | Maya/3ds Max + ZBrush + Substance [EST, not confirmed in sources]; photogrammetry for sets (A Mortal's Journey) | Front-loaded |
| Mocap / layout | Fight and acting capture; camera and blocking decided live on stage | Actors + stunt/fight choreographer | Optical mocap (66 cameras for A Mortal's Journey) ([SMZDM](https://post.smzdm.com/p/al3qnzk8/)) | Capture days per arc [EST] |
| Animation / cleanup | Keyframe polish on mocap; facial animation | **Largely outsourced** to small teams (e.g. a 4-person supplier billing RMB 4.12M/year) ([10jqka](https://news.10jqka.com.cn/20260917/c680022645.shtml)) | Maya [EST] | Rolling, with A/B team alternation ([The Paper](https://m.thepaper.cn/baijiahao_10309399)) |
| FX | Spirit rings, sword trails, auras; S-D difficulty grading at feature level | FX team; art-directed beats simulated | Houdini/engine particles [EST]; hand-controlled sim (Ne Zha 2) | S-tier shots take months (features) |
| Cloth / hair | Layered robes and long hair | Tech-anim | Sim + hand fixes (Light Chaser's 8-layer robe problems) | — |
| Lighting / render | Real-time (Xuanji since 2016; A Mortal's Journey on UE5) or offline cloud render (features) | Lighting team | UE5 / proprietary real-time / cloud farms (Alibaba, Rayvision) | 147 h per episode (A Mortal's Journey ep 170) vs 17 h per **frame** (Yang Jian) |
| Comp / grade / sound / delivery | Weekly drop on platform | Post team | — | Weekly cadence for "年番" |

## 3. Costs / team / timeline across productions

| Production | Format | Team / studios | Cost | Timeline | Source |
|---|---|---|---|---|---|
| Soul Land (Xuanji × Tencent) | 3D weekly series, 2018- | Xuanji has 803 staff total (all projects); heavy outsourcing | **Not disclosed.** Xuanji 2025 revenue RMB 402M, margin 55% | Annual "年番" since S2; weekly | [10jqka](https://news.10jqka.com.cn/20260917/c680022645.shtml), [The Paper](https://m.thepaper.cn/baijiahao_10309399) |
| A Mortal's Journey (Wanweimao / Original Force) | 3D weekly series | 66-camera mocap stage; team size n/a | n/a; merch crowdfunding raised RMB 40.25M | 170+ episodes; 6-month pause for UE5 upgrade | [SMZDM](https://post.smzdm.com/p/al3qnzk8/) |
| Industry average series (2024) | 3D/2D web series | 15 studios make >50% of output | n/a | ~18 months; 23-26 episodes per season | [Huxiu](https://www.huxiu.com/article/4030846.html) |
| Ne Zha (2019) | Feature | ~1,600 people, 20+ teams | n/a | — | [The Paper](https://m.thepaper.cn/newsDetail_forward_27221022) |
| Ne Zha 2 (2025) | Feature | 4,000+ people, 138 teams (half <20 people) | Budget not in sources | 5 years; 2,400+ shots / 1,900+ FX | [OurChinaStory](https://www.ourchinastory.com/en/14344/Ne-Zha-2%EF%BD%9CHow-difficult-is-it-to-produce-Ne-Zha-2), [ifeng](https://news.ifeng.com/c/8gYUoKhbjrJ) |
| New Gods: Yang Jian (Light Chaser) | Feature | Studio about 300 staff | n/a; 360M core-hours render | 17 h/frame average | [DoNews](https://www.donews.com/news/detail/1/3228143.html), [AWN](https://www.awn.com/animationworld/new-gods-yang-jian-fuses-ancient-chinese-folklore-steampunk-cg) |
| Black Myth: Wukong final short 《未尽》 | ~6-minute 2D short | Wolf Smoke (core team of 3) + 3 partner companies; in-betweening outsourced | "Not very profitable"; no figure | >1 year; boards 3-4 months | [QQ](https://news.qq.com/rain/a/20240921A04PEB00) |
| AI 漫剧 (commercial, 2026) | AI-generated vertical series | Editor → small team incl. AI trainer | **RMB 650-3,000/min** (~US$90-420/min [EST at ~7.1 RMB/USD]) | 3-12 working days per minute | [Sohu](https://m.sohu.com/a/1081773113_120949282) |
| AI micro-drama (Soochow estimate) | AI drama | — | RMB 1,000-2,500/min (from 2,000-5,000) | Efficiency +50-80% | [Jiemian](https://en.jiemian.com/article/13650653.html) |

## 4. What a solo Blender/Unreal creator can steal
1. **Plan as an annual series, not a film.** Soul Land's edge came from release cadence: a permanent asset set, weekly drops and A/B alternation. Solo version:
   - Alternate an "A week" (board + mocap + layout for scene N+1) with a "B week" (lighting, FX, comp for scene N).
   - That way a 60-90 s Short ships every week while the ~20-minute episode assembles from them.
2. **Invest once in assets and reuse them across seasons.** Web donghua amortize hero rigs, costumes and sets over 100+ episodes. Build a small number of high-quality Pandava/Kaurava rigs and 5-8 modular sets (Hastinapura court, forest, Kurukshetra field kit) before episode 1. Then lock them, because a UE4→UE5-style mid-run upgrade cost A Mortal's Journey six months.
3. **Use real-time final render.** Xuanji added real-time rendering for throughput, and A Mortal's Journey renders episodes in UE5. Do layout and preview in Blender (EEVEE) and finals in UE5 Movie Render Queue on the RTX 5090. Avoid offline renders at 17 h per frame like Light Chaser's; that budget only exists on a 2,000-node cloud.
4. **Decide the camera at capture time and act it out yourself.** Ne Zha 2's director acted out about 70% of shots as reference. A Mortal's Journey locked blocking live on the mocap stage. For a solo creator that means:
   - Self-record video reference or cheap mocap (phone or suit) for every acting beat.
   - Build a **reusable fight-move library** (archery draw, chariot stance, mace swings, gada duel loops) and retarget it across characters.
5. **Grade every shot's difficulty S/A/B/C/D before production** (Ne Zha 2 practice). Budget only 1-2 "S" FX shots per episode, such as the Brahmastra or Arjuna's divine weapons, and make the rest C/D shots that reuse templates.
6. **Use FX templates instead of per-shot simulation.** Spirit-ring-style aura FX in weekly donghua are effectively a kit. Build three or four reusable kits and recolor or retime them per character:
   - Divine-weapon glow.
   - Arrow trail.
   - Chakra aura.
   - Dust/impact.
   - Ne Zha 2 rejected raw simulation in favor of **hand-art-directed fragments**. That suits the plan of hand-drawn 2D FX over 3D: draw FX in Blender Grease Pencil and composite.
7. **Keep design and key animation yourself; farm out the mass work.** Wolf Smoke (core team of 3) keeps design and keys in house and outsources in-betweens. Xuanji relies on 4-person subcontractors. A tiny budget can buy discrete chunks: crowd animation passes, prop modeling, or AI-assisted in-betweens and cleanup.
8. **Fit the story to the music, and cut ruthlessly.** The Wukong short shipped only 60-70% of planned detail and structured the whole short around one track. For 60-90 s Shorts, cut each scene to a pre-chosen music cue.
9. **Use AI narrowly, where Chinese studios also do.** Xuanji's own filing says AI is supplementary, and AI 漫剧 producers admit facial nuance fails. Reasonable uses:
   - Concept and storyboard ideation.
   - Background plates or matte paintings.
   - Voice/temp audio.
   - Upscaling and frame interpolation.
   
   Keep characters, faces and acting as rigged 3D for consistency. Also note that the market is flooded with RMB 650-3,000/min AI content, so a clearly hand-crafted painterly look is a differentiator.
10. **Cloth and layered costumes.** Light Chaser's 8-layer robes stuck together in simulation. For dhotis, angavastrams and sashes, use one simulated outer layer plus rigged or skinned under-layers, and cache per shot.

---

## 5. Sources

### Read (fetched) — 16 WebFetch calls, 15 with content
1. https://www.ourchinastory.com/en/14344/Ne-Zha-2%EF%BD%9CHow-difficult-is-it-to-produce-Ne-Zha-2 — Ne Zha 2: 4,000+ staff, 138 teams, 1,900+ FX shots, cloud render.
2. https://news.10jqka.com.cn/20260529/c677091243.shtml — Xuanji IPO financials, Tencent stake, revenue mix.
3. https://m.thepaper.cn/newsDetail_forward_34348986 — Xuanji vs AI drama; Hongguo DAU; Xuanji AI stance; Original Force margin.
4. https://news.10jqka.com.cn/20260917/c680022645.shtml — Xuanji outsourcing suppliers, 803 staff, IPO raise plan.
5. https://m.sohu.com/a/1081773113_120949282 — AI 漫剧 price tiers RMB 650-3,000/min, hours per minute.
6. https://post.smzdm.com/p/al3qnzk8/ — A Mortal's Journey: 66-camera mocap, UE5, render times (secondary blog).
7. https://www.huxiu.com/article/4030846.html — 2025 donghua trend report: 3D >60%, ~18-month cycle, platform title counts.
8. https://m.thepaper.cn/baijiahao_10309399 — Soul Land 3-year retrospective: annual model, A/B teams, real-time rendering.
9. https://m.thepaper.cn/newsDetail_forward_27221022 — Industrialization history; Ne Zha 1 crew size.
10. https://shine.cn/news/in-focus/2503145937 — FAILED (302 redirect, not followed; no content).
11. https://www.awn.com/animationworld/new-gods-yang-jian-fuses-ancient-chinese-folklore-steampunk-cg — Light Chaser ~300 staff; cloth problems.
12. https://news.ifeng.com/c/8gYUoKhbjrJ — Ne Zha 2 S-D FX grading, rejections, timelines.
13. https://www.donews.com/news/detail/1/3228143.html — Yang Jian: 360M core-hours, 17 h/frame, Alibaba Cloud.
14. https://news.qq.com/rain/a/20240921A04PEB00 — Wolf Smoke on the Black Myth: Wukong final short (85 shots, >1 year).
15. https://en.jiemian.com/article/13650653.html — AI animated micro-drama economics (19k titles, RMB/min).
16. https://www.36kr.com/p/3251061123506439 — 2025 Chinese animation studio tier list (57 studios).
(**Counted: 15 read with content; 1 failed (#10).**)

### Seen in search results only — 40 (not verified; titles only)
- https://www.sz.gov.cn/en_szgov/news/latest/content/post_12055568.html (Ne Zha 2, Shenzhen)
- https://awn.com/news/base-fx-powers-triumphant-return-nezha-nezha-2 (Base FX on Ne Zha 2)
- https://stdaily.com/web/English/2025-02/24/content_299657.html (Ne Zha 2 tech)
- https://en.people.cn/n3/2025/0218/c90000-20277887.html (domestic 3D animators on Ne Zha 2)
- https://en.people.cn/n3/2025/0213/c90000-20276231.html (Ne Zha 2 documentary, 5-year odyssey)
- https://m.thepaper.cn/newsDetail_forward_30061620 (Ne Zha 2 producer 刘文章 interview)
- https://www.bjnews.com.cn/detail/1741048244168228.html (Ne Zha 2 crowd scale)
- https://www.nbcnewyork.com/news/business/money-report/the-record-breaking-run-of-ne-zha-2-may-seem-like-a-surprise-it-shouldnt-be/ (CNBC on Ne Zha 2)
- https://finance.ifeng.com/c/8vw7oLj1V1G (Xuanji IPO: no own new series in 3 years)
- https://news.10jqka.com.cn/20260525/c676929354.shtml (Xuanji first IPO inquiry)
- https://cj.sina.com.cn/articles/view/7514592249/1bfe793f9020020bbe (Xuanji as Tencent "OEM")
- https://finance.ifeng.com/c/8xKPq1rglVv (Xuanji IPO profile)
- https://www.toutiao.com/zixun/7507395020895455244 (Xuanji chairman on virtual idols)
- https://pdf.dfcfw.com/pdf/H2_AN202412271641444875_1.pdf (filing PDF, likely Xuanji)
- https://www.bilibili.com/read/cv48082138 (A Mortal's Journey 2026 production deep-dive)
- https://www.36kr.com/p/1520926349365124 (Original Force virtual humans)
- https://www.thepaper.cn/newsDetail_forward_28827515 (Wukong cinematics)
- https://www.gcores.com/articles/187061 (Wukong chapter animation)
- https://news.ycwb.com/2024-09/07/content_52912838.htm (Wukong cutscene team)
- https://en.people.cn/n3/2024/0827/c90000-20210630.html (kung-fu master mocap for Wukong)
- https://www.unrealengine.com/ja/developer-interviews/black-myth-wukong-wows-with-ue5-early-access-visuals (UE interview, Black Myth)
- https://www.creativebloq.com/3d/video-game-design/fascinating-video-shows-the-real-world-actors-behind-black-myth-wukong-characters (Wukong actors)
- https://awn.com/animationworld/wolf-smoke-studio-and-state-chinese-animation (Wolf Smoke)
- https://acas.world/?p=2313 (Scissor Seven director interview)
- https://www.animenewsnetwork.com/feature/2018-03-14/haoliners-anime-and-the-future-of-chinese-animation/.128871 (Haoliners)
- https://en.wikipedia.org/wiki/Link_Click (Link Click)
- https://www.foundry.com/insights/film-tv/breathing-light-into-white-snake (White Snake lighting, Nuke/Katana?)
- https://awn.com/news/light-chaser-builds-fast-sustainable-lighting-pipeline-chinas-little-door-gods (Light Chaser lighting pipeline)
- https://www.cartoonbrew.com/feature-film/changan-light-chaser-animation-zou-jing-230349.html (Chang'An)
- https://www.unrealengine.com/spotlights/unreal-engine-delivers-speed-and-cost-efficiency-for-the-new-wave-of-kids-animation (UE animation spotlight)
- https://www.unrealengine.com/spotlights/how-an-indie-animation-team-of-four-uses-ue5-to-produce-bellyfant (4-person UE5 team)
- https://www.caixinglobal.com/2026-06-01/cover-story-how-ai-took-over-chinas-micro-drama-industry-in-90-days-102449814.html (AI took over micro-drama)
- https://www.caixinglobal.com/2026-03-17/chinas-short-drama-makers-rush-to-ride-ai-boom-as-production-costs-plunge-102423944.html (AI cost plunge)
- https://www.scmp.com/tech/tech-trends/article/3362333/how-bytedances-seedance-model-empowers-chinas-nascent-ai-comic-drama-industry (Seedance & AI comic drama)
- https://petapixel.com/2026/08/13/ai-is-killing-off-chinese-microdramas/ (AI micro-dramas)
- https://www.36kr.com/p/3698752894774917 (AI漫剧 2026 industrialization)
- https://money.udn.com/money/story/124921/9903033 (AI漫剧 cuts cost 90%, 99.9% flop)
- https://www.cartoonbrew.com/feature-film/chinese-streamer-bilibili-unveils-68-title-animation-pipeline-as-demand-for-local-productions-skyrockets-233267.html (Bilibili 68-title slate)
- https://www.itiger.com/news/1101375039 (Bilibili 2026-27 slate)
- https://m.thepaper.cn/newsDetail_forward_33449590 (Tencent Video animation strategy)

### Gaps (not found)
- Soul Land cost per minute or episode, team size, and mocap and DCC tools. Xuanji's "real-time rendering" engine is not named.
- Ne Zha 2 budget.
- Link Click and Scissor Seven team sizes and costs.
- Tencent Video and Bilibili animation spend in RMB.
