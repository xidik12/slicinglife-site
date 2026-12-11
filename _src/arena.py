"""Elemental Arena showcase page, migrated from the arena's own landing, waitlist, guide, setup and shop pages.
Play/sign-up links go to the live app. Real captures sit in browser frames; beast sprites sit in device screens."""
import html
esc = html.escape

LIVE = "https://arena.incognitogeneration.com"
DESC = "Elemental Arena: a palm-sized voice puck with two lives. An AI companion that talks, feels and remembers, and a fighter that duels other players by voice. Winner, Robotics & Physical AI track, Agentic AI Build Week 2026."
A = "/assets/ig/img/arena/"

ELEMENTS = [("fire", "#ff7a3d", "\U0001F525"), ("ice", "#5fe3e3", "❄️"), ("air", "#9bdcff", "\U0001F32C️"), ("earth", "#c09a72", "⛰️"),
            ("lightning", "#f4d92b", "⚡"), ("water", "#4d97ff", "\U0001F30A")]
BEASTS = "dragon wolf phoenix kraken golem tiger serpent raven scorpion bear fox monkey lion fish shark owl rabbit turtle frog cat panda deer octopus hawk lizard".split()
FEATURES = [
    ("A real AI assistant", "Ask it anything: dinosaurs, space, the time, the weather, a translation. It answers from what it knows and looks up what it doesn't."),
    ("Real conversation", "Not scripted buttons. A natural back-and-forth voice companion that listens, answers and talks like it means it."),
    ("40+ emotions", "Its own animated face and voice for every feeling. It laughs, cries, dances, sulks after a loss and throws its own attack in a fight."),
    ("Voice battles", "Two companions' AIs duel over spoken energy rounds. Momentum builds to elemental ultimates and sudden death decides the close ones."),
    ("They notice each other", "Put two together and they talk on their own, becoming friends or rivals based on who they are and past battles."),
    ("Stories, riddles and games", "A brand-new tale every time, plus riddles, quizzes, word games and songs, in its own character's voice."),
    ("Remembers and grows", "Your name, your favourites, the moments that mattered. It levels up the more you use it, and its whole self travels with it."),
    ("Artifacts and ranks", "Unique serial-numbered artifacts merge into your companion: its art is reforged wearing them and it climbs from C to legendary SSS."),
    ("Parents stay in control", "Pick exactly what each companion can do. Grown-up tools are off for kids by default, plus bedtime mode and topic controls."),
    ("Bring your own brain", "Runs on your own AI key: your data, your model, your privacy. Fully bilingual in English and Russian, switching mid-sentence."),
]
EMOTIONS = ["happy", "laughing", "dancing", "loving", "silly", "shocked", "crying", "angry", "resting"]
STEPS = [
    ("Pair your puck", "One step puts Elemental Arena on the device. It shows a pairing code: type it in and the puck is yours. No puck? Play in the browser.", "landing-top-1440.webp", "The Elemental Arena home page"),
    ("Summon a character", "Pick an element, a beast and a temperament. The arena forges a one-of-a-kind companion with its own art, voice, lore and signature moves.", "create-top-1440.webp", "Creating a companion"),
    ("Talk, play, battle", "Ask it anything, ask for a story, or say &quot;challenge Storm&quot; and let two minds duel. Win to climb the leaderboard.", "guide-battle-demo-desktop-1440.webp", "A live battle from the game's own engine"),
    ("Grow together", "It remembers you and levels up: Hatchling, Scout, Adventurer, Guardian, Champion, Sage, Legend.", "shop-desktop-1440.webp", "The artifact shop"),
]

# items and realm tiles: lossless WebP of the pixel-art PNGs, with their real sizes
ITEMS = [("party_hat", 81, 122), ("starlight_halo", 161, 107), ("star_scepter", 106, 162), ("robo_helper", 256, 256), ("hot_spring", 256, 256), ("wise_tree", 256, 256)]
TILES = [("volcano", 256), ("ice", 256), ("sea", 240), ("forest", 256)]


def beast(g, attack, label="A generated pixel-art beast, idle"):
    """Beast loops are muted MP4s (2x nearest-neighbour, about a third of the old GIFs); ig.js loads them near the
    viewport, plays them only while visible and never under reduced motion; the WebP poster is the still."""
    atk = f' data-attack="{A}beasts/beast{g}_attack.mp4"' if attack else ""
    return (f'<video class="loopv" muted loop playsinline preload="none" width="240" height="240" aria-label="{label}" '
            f'poster="{A}beasts/beast{g}_idle.webp" data-loop="{A}beasts/beast{g}_idle.mp4"{atk}></video>')


CSS = """<style>
.puck{position:relative;width:min(360px,72vw);aspect-ratio:1;border-radius:50%;margin:auto;background:radial-gradient(circle at 35% 25%,#3a3550,#14121f 60%,#08070d);box-shadow:inset 0 -18px 40px #000a,inset 0 6px 14px #ffffff1f,0 40px 90px -30px #000;display:grid;place-items:center}
.puck::before{content:"";position:absolute;inset:-3%;border-radius:50%;border:1px solid oklch(0.5 0.12 290 / .5)}
.puck .screen{width:58%;aspect-ratio:1;border-radius:18px;overflow:hidden;background:#000;box-shadow:0 0 0 6px #0b0a12,0 0 0 7px #ffffff22}
.puck .screen video,.puck .screen img{display:block;width:100%;height:100%;object-fit:cover;image-rendering:pixelated}
.puck .mic{position:absolute;bottom:9%;width:22%;height:6px;border-radius:6px;background:repeating-linear-gradient(90deg,#000 0 4px,#2a2838 4px 8px)}
.emos{display:grid;grid-template-columns:repeat(9,1fr);gap:8px}
@media(max-width:760px){.emos{grid-template-columns:repeat(3,1fr)}}
.emo{text-align:center}.emo img{width:100%;max-width:120px;margin:auto;image-rendering:auto}
.emo figcaption{font-size:var(--fs-label);color:var(--muted);margin-top:4px}
.featlist{display:grid;grid-template-columns:1fr 1fr;gap:0 clamp(24px,5vw,72px);border-top:1px solid var(--line-soft)}
.featlist>div{padding:20px 0;border-bottom:1px solid var(--line-soft)}
.featlist h3{font-size:1.375rem;margin-bottom:6px}.featlist p{color:var(--ink-2);font-size:var(--fs-small)}
@media(max-width:760px){.featlist{grid-template-columns:1fr}}
.steps{display:grid;grid-template-columns:1fr 1fr;gap:clamp(28px,4vw,48px)}
@media(max-width:860px){.steps{grid-template-columns:1fr}}
.step .n{font-family:var(--display);font-size:2.5rem;line-height:1;color:var(--accent);font-variant-numeric:lining-nums}
.step h3{margin:8px 0}.step p{color:var(--ink-2);font-size:var(--fs-small);margin-bottom:18px;max-width:52ch}
.ringwrap{position:relative;width:min(500px,88vw);aspect-ratio:1;margin:auto}
.ringwrap .node{--r:min(196px,33vw);position:absolute;left:50%;top:50%;width:96px;height:96px;margin:-48px;border-radius:50%;display:grid;place-items:center;align-content:center;gap:2px;background:radial-gradient(circle at 50% 30%,color-mix(in srgb,var(--c) 38%,transparent),oklch(0.16 0.03 285) 72%);border:1px solid color-mix(in srgb,var(--c) 55%,transparent);transform:rotate(calc(var(--k)*60deg - 90deg)) translate(var(--r)) rotate(calc(var(--k)*-60deg + 90deg));transition:scale .3s var(--ease),opacity .3s;color:var(--ink)}
@media(max-width:520px){.ringwrap .node{width:72px;height:72px;margin:-36px}.ringwrap .node i{font-size:22px!important}}
.ringwrap .node i{font-style:normal;font-size:28px}
.ringwrap .node b{font-size:var(--fs-label);font-weight:600}
.ringwrap .node.on{scale:1.14;box-shadow:0 0 0 2px var(--c)}.ringwrap .node.prey{opacity:.55;scale:.92}.ringwrap .node.pred{box-shadow:0 0 0 2px oklch(0.6 0.12 290)}
.ringwrap svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.ringwrap .core{position:absolute;left:50%;top:50%;translate:-50% -50%;text-align:center;width:min(200px,40vw)}
.ringwrap .core b{font-family:var(--display);font-size:clamp(2.25rem,6vw,3.25rem);line-height:1;display:block;color:var(--accent)}
.ringwrap .core span{font-size:var(--fs-small);color:var(--ink-2)}
.beasts{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}
@media(max-width:760px){.beasts{grid-template-columns:repeat(3,1fr)}}
.beast{aspect-ratio:1;border-radius:12px;overflow:hidden;background:#000;box-shadow:inset 0 0 0 1px oklch(0.35 0.02 285),0 0 0 4px oklch(0.1 0.01 285)}
.beast video{display:block;width:100%;height:100%;object-fit:cover;image-rendering:pixelated}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.rules{display:grid;grid-template-columns:1fr 1fr;gap:0 32px;border-top:1px solid var(--line-soft);margin-top:8px}
.rules>div{padding:18px 0;border-bottom:1px solid var(--line-soft)}.rules h3{font-size:1.25rem;margin-bottom:6px}.rules p{color:var(--ink-2);font-size:var(--fs-small)}
@media(max-width:600px){.rules{grid-template-columns:1fr}}
.ranks{display:flex;gap:8px;align-items:flex-end;margin-top:24px;max-width:420px}
.rk{flex:1;display:grid;place-items:center;font-weight:700;font-size:1.25rem;border-radius:8px;height:calc(44px + var(--i)*18px);background:var(--bg-3);border:1px solid var(--line-soft);font-variant-numeric:lining-nums}
.rk:last-child{background:var(--violet-deep);border-color:var(--violet);color:var(--ink)}
.realm{display:grid;grid-template-columns:repeat(2,minmax(0,200px));gap:12px;justify-content:center}
.realm img{width:100%;aspect-ratio:1;object-fit:cover;image-rendering:pixelated;border-radius:10px;box-shadow:inset 0 0 0 1px var(--line)}
.items{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;align-items:flex-end;margin-top:20px}
.items img{height:72px;width:auto;image-rendering:pixelated}
</style>"""


def body(ICON, pic, chip, facts, browser):
    ring = "".join(f'<button class="node" style="--c:{c};--k:{i}" data-el="{n}" aria-pressed="false" aria-label="{n.title()}: beats {ELEMENTS[(i + 1) % 6][0]}"><i aria-hidden="true">{e}</i><b>{n.title()}</b></button>' for i, (n, c, e) in enumerate(ELEMENTS))
    gal = "".join(f'<figure class="beast">{beast(g, True)}</figure>' for g in [1, 2, 3, 6, 7, 21])
    emos = "".join(f'<figure class="emo"><img src="{A}companion-emotions/47-{e}.webp" alt="The companion feeling {e}" width="240" height="240" loading="lazy"><figcaption>{e.title()}</figcaption></figure>' for e in EMOTIONS)
    feats = "".join(f'<div><h3>{esc(t)}</h3><p>{esc(d)}</p></div>' for t, d in FEATURES)
    steps = "".join(f'<div class="step" data-reveal><span class="n">{i + 1:02d}</span><h3>{t}</h3><p>{d}</p>{browser(A + img, alt, "arena.incognitogeneration.com")}</div>' for i, (t, d, img, alt) in enumerate(STEPS))
    beasts = "".join(f"<span class='chip plain'>{b.title()}</span>" for b in BEASTS)
    items = "".join(f'<img src="{A}items/{n}.webp" alt="{n.replace("_", " ")}" width="{w}" height="{h}" loading="lazy" decoding="async">' for n, w, h in ITEMS)
    tiles = "".join(f'<img src="{A}realm-tiles/home_{n}.webp" alt="The {n} realm" width="{w}" height="{w}" loading="lazy" decoding="async">' for n, w in TILES)
    ranks = "".join(f"<div class='rk' style='--i:{i}'>{r}</div>" for i, r in enumerate(["C", "B", "A", "S", "SS", "SSS"]))
    arrow = ICON["arrow"]
    return CSS + f"""
<section class="hero" style="background:radial-gradient(90% 70% at 75% 30%, oklch(0.24 0.08 40 / .5) 0%, transparent 60%)">
  <div class="wrap hero-grid">
    <div>
      <div class="chapter-meta" data-load><span class="chip live">Winner · Agentic AI Build Week 2026</span></div>
      <h1 data-load style="--d:1">A creature that talks, feels and remembers.</h1>
      <p class="lede" data-load style="--d:2">Elemental Arena turns a palm-sized puck into a one-of-a-kind AI companion: a conversational assistant, a storyteller, and a fighter that duels other players in real time, narrating every round out loud. Browser players fight in the same arena with no hardware at all.</p>
      <div class="btn-row" data-load style="--d:3">
        <a class="btn" href="{LIVE}/create" target="_blank" rel="noopener">Create your companion {arrow}</a>
        <a class="btn ghost" href="/games/?wl=elemental-arena#waitlist">Join the waitlist</a>
      </div>
    </div>
    <div data-load="fade" style="--d:2"><div class="puck"><div class="screen">{beast(1, False, "A beast idling on the puck's screen")}</div><div class="mic"></div></div></div>
  </div>
</section>

<section class="sec band deep" aria-labelledby="win-h">
  <div class="wrap split">
    <div><h2 id="win-h">Winner, Robotics &amp; Physical AI track</h2></div>
    <div><p class="lede">Agentic AI Build Week 2026 by GenAI Fund in Ho Chi Minh City, 8 to 12 July 2026, the largest buildathon held in ASEAN. Covered by Nhân Dân, VietnamPlus, CafeF and vietnam.vn.</p>
      <p class="statline" style="margin-top:24px"><span><b>3,000+</b>builders</span><span><b>400+</b>projects</span><span><b>1st</b>Robotics &amp; Physical AI</span><span><b>7</b>elements</span></p></div>
  </div>
</section>

<section class="sec" aria-labelledby="lives-h">
  <div class="wrap split wide-right">
    <div>
      <h2 id="lives-h">One puck. A friend and a fighter.</h2>
      <p class="prose" style="margin-top:18px">Say its name and it wakes up: it tells a story, runs a quiz in your language, remembers what you talked about yesterday, or looks at what you're holding. Say &quot;start a battle&quot; and the same device becomes a fighter: its beast appears on screen, an AI strategist plans each round, and it narrates the fight while your opponent's puck, across the table or across the world, narrates the other side.</p>
      <ul class="ticks"><li>240x240 screen where the beast lives, microphone and speaker</li><li>Wake word on device, updates over WiFi, no app needed</li><li>Messages to friends: &quot;tell Frost I said hi&quot;</li><li>Camera build that can see what you're holding</li></ul>
    </div>
    <div data-reveal="plate">{browser(A + "create-top-1440.webp", "Summoning a companion in Elemental Arena", "arena.incognitogeneration.com/create")}</div>
  </div>
</section>

<section class="sec band raised" aria-labelledby="feel-h">
  <div class="wrap">
    <div class="head"><h2 id="feel-h">Over 40 hand-drawn expressions.</h2><p>It laughs at your jokes, cries when it's sad, dances when it wins and sulks after a lost battle. You see every feeling on its face.</p></div>
    <div class="emos">{emos}</div>
  </div>
</section>

<section class="sec" aria-labelledby="can-h">
  <div class="wrap"><div class="head"><h2 id="can-h">A companion, an assistant and a game.</h2></div><div class="featlist">{feats}</div></div>
</section>

<section class="sec band deep" id="how" aria-labelledby="how-h">
  <div class="wrap"><div class="head"><h2 id="how-h">Four steps to your companion.</h2></div><div class="steps">{steps}</div></div>
</section>

<section class="sec" aria-labelledby="ring-h">
  <div class="wrap split">
    <div>
      <h2 id="ring-h">Seven elements. One ring.</h2>
      <p class="prose" style="margin-top:18px">Each element beats the next one around the circle: fire, ice, air, earth, lightning, water, then fire again. Hit someone you're strong against for x1.75 damage, someone you're weak against for x0.67. Poison is the odd one out: strong against water and earth, weak against fire and air, and nothing is strong against it.</p>
      <p class="muted" style="margin-top:14px;font-size:var(--fs-small)">Tap an element to see what it beats.</p>
    </div>
    <div class="ringwrap" data-ring>
      <svg viewBox="-260 -260 520 520" aria-hidden="true"><circle r="196" fill="none" stroke="oklch(0.45 0.08 290)" stroke-width="1.5" stroke-dasharray="4 10"/></svg>
      {ring}
      <div class="core" aria-live="polite"><b>x1.75</b><span data-ring-text>Fire burns ice</span></div>
    </div>
  </div>
</section>

<section class="sec flush" aria-labelledby="beasts-h">
  <div class="wrap">
    <div class="head"><h2 id="beasts-h">Twenty-five beasts. No two alike.</h2><p>Every beast is generated: species, stats, personality, art and voice, plus a parts roll for crest, armour, natural weapon, aura, stance and eye glow. Hover a beast to see it attack.</p></div>
    <div class="beasts">{gal}</div>
    <div class="chips" style="margin-top:24px">{beasts}</div>
  </div>
</section>

<section class="sec" aria-labelledby="duel-h">
  <div class="wrap split flip">
    <div data-reveal="plate">{browser(A + "guide-battle-demo-desktop-1440.webp", "A battle played live by the game's engine", "arena.incognitogeneration.com/guide")}</div>
    <div>
      <h2 id="duel-h">Plan together. Strike together.</h2>
      <p class="prose" style="margin:16px 0 18px">The Momentum Duel: both players plan at the same time. By voice you just say &quot;start a battle&quot; and the AI strategist plans and narrates every round.</p>
      <div class="rules">
        <div><h3>Energy</h3><p>Every round each creature spends energy on attacks and guards. More energy, harder hit. Swift fighters get more, tough ones get more health.</p></div>
        <div><h3>Guards</h3><p>A guard softens a hit, never by more than three quarters. At least 1 damage always gets through.</p></div>
        <div><h3>Momentum</h3><p>Clean hits fill the bar. At 100 your creature fires its Ultimate by itself, for about double damage.</p></div>
        <div><h3>Sudden death</h3><p>Nobody goes home with a draw. Past the round cap both drop to 6 health and the next clean hit ends it.</p></div>
      </div>
    </div>
  </div>
</section>

<section class="sec band raised" aria-labelledby="realm-h">
  <div class="wrap split">
    <div>
      <h2 id="realm-h">Collect. Merge. Ascend.</h2>
      <p class="prose" style="margin-top:18px">Your companion lives in a realm shaped by its element. Fifty-four things to find: wearables that become part of your companion forever when merged, its art redrawn wearing them, and artifacts that turn its land into a home. Ranks climb from C to legendary SSS, and the bonus is deliberately small: buying things never simply buys wins.</p>
      <div class="ranks" aria-label="Ranks from C to SSS">{ranks}</div>
    </div>
    <div><div class="realm">{tiles}</div><div class="items">{items}</div></div>
  </div>
</section>

<section class="sec" aria-labelledby="care-h">
  <div class="wrap split top">
    <div><h3 id="care-h">Parents stay in control</h3><ul class="ticks"><li>Pick exactly what each companion can do; unchecked abilities are hidden entirely</li><li>Email, messaging and calendar are off for kids by default</li><li>Bedtime mode: it speaks softly, offers sleepy stories and won't start chats</li><li>Topic controls</li></ul></div>
    <div><h3>Bring your own brain</h3><ul class="ticks"><li>Runs on your own AI key: OpenAI, Anthropic, Gemini or open-source models</li><li>Your data, your model, your privacy</li><li>Fully bilingual in English and Russian, switching mid-sentence</li><li>A new bedtime story every night, in its own voice</li></ul></div>
  </div>
</section>

<section class="sec band plum" aria-labelledby="summon-h">
  <div class="wrap split">
    <h2 id="summon-h">Summon your companion.</h2>
    <div><p class="lede" style="margin-bottom:24px">Play in the browser today. The puck hardware is being finished: join the waitlist to be first in line.</p>
      <div class="btn-row"><a class="btn" href="{LIVE}/create" target="_blank" rel="noopener">Create your companion {arrow}</a><a class="btn ghost" href="/games/?wl=elemental-arena#waitlist">Join the waitlist</a><a class="btn ghost" href="{LIVE}/guide" target="_blank" rel="noopener">Read the guide</a><a class="btn ghost" href="{LIVE}/flash" target="_blank" rel="noopener">I already have a puck</a></div></div>
  </div>
</section>"""
