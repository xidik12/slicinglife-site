"""Game data for the studio site: copy, facts, status and the one hero visual per game.
Copy is carried over from the v2 site (_src/legacy/games.html plus the live Pose Runner edit, 3969041).
Media blocks are functions so they can call the layout helpers in build.py (injected as H)."""
H = None  # set by build.py

I = "/assets/studio/img/games/"
K = "/assets/ig/img/krai/"
A = "/assets/ig/img/arena/"
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>'

STATUS = {"beta": ("beta", "In beta"), "live": ("live", "Out now"), "dev": ("dev", "In development"), "award": ("live", "Award winner")}
STORES = {
    "slicing-life": {"ios": "https://apps.apple.com/app/id6805911559", "android": "https://play.google.com/store/apps/details?id=com.incognitogeneration.slicinglife"},
    "springbound": {"ios": "https://apps.apple.com/app/id6809342595"},
}
ORDER = ["final-stand", "elemental-arena", "slicing-life", "springbound", "krai", "little-secrets", "pose-runner"]
CHAMPIONS = [("Nyxara", "Hooded blade dancer", I + "final-stand/hero-nyxara.jpg", "Nyxara, a hooded blade dancer"),
             ("Groth", "Minotaur warrior", I + "final-stand/hero-groth.jpg", "Groth, a minotaur warrior"),
             ("Lunara", "Moonlit archer", I + "final-stand/hero-lunara.jpg", "Lunara, a moonlit archer"),
             ("Dreadmaw", "Armored brute", I + "final-stand/hero-dreadmaw.jpg", "Dreadmaw, an armored brute")]
WAITLIST = [("final-stand", "Final Stand", "Beta access", I + "final-stand/app-icon-128.webp"),
            ("elemental-arena", "Elemental Arena", "Voice puck launch", A + "companion-emotions/47-happy.webp"),
            ("little-secrets", "Little Secrets", "Launch news", I + "little-secrets/icon-128.webp"),
            ("pose-runner", "Pose Runner", "Launch news", I + "pose-runner/thumb-96.webp"),
            ("krai", "K.R.A.I", "Playtest invite", K + "krai-motherland-thumb-96.webp")]


def wl(sid, label):
    return f'<a class="btn" href="/games/?wl={sid}#waitlist">{label}</a>'


def _plate(src, alt, w, h, ratio, webp=None, grade=True, sizes="(max-width: 900px) 92vw, 560px", pos=None):
    return f'<figure class="plate {"grade " if grade else ""}{ratio}">{H.pic(src, alt, w, h, webp=webp, sizes=sizes, pos=pos)}</figure>'


def _shots(items, n=3, ratio="r-16x10", grade=False):
    return f'<div class="shots" style="--n:{n}">' + "".join(_plate(u, a, w, h, ratio, webp=wp, grade=grade, sizes="(max-width: 640px) 46vw, 200px") for u, a, w, h, wp in items) + "</div>"


def media_arena():
    return H.browser(A + "landing-top-1440.webp", "The Elemental Arena home page: a creature that talks, feels and remembers", "arena.incognitogeneration.com")


def media_slicing():
    shots = [("/assets/screens/1_title.jpg", "Title screen over a pixel-art night skyline", 645, 1398), ("/assets/screens/2_play.jpg", "A level in play", 645, 1398), ("/assets/screens/4_chars.jpg", "The runner roster", 645, 1398)]
    return f'<div class="stage" data-accent="slicing-life">{H.device_phones(shots)}</div>'


def media_springbound():
    shots = [(I + "springbound/shot-01-launch.jpg", "Aiming a launch", 414, 900), (I + "springbound/shot-02-journey.jpg", "Climbing the garden", 414, 900), (I + "springbound/shot-03-collection.jpg", "Collection screen", 414, 900)]
    return f'<div class="stage" data-accent="springbound">{H.device_phones(shots, "sb")}</div>'


def media_krai():
    return (H.browser(K + "combat-ui.webp", "Hex-grid tactical combat in the K.R.A.I prototype", "K.R.A.I prototype", webp=[(K + "combat-ui-1280.webp", 1280)], w=1920, h=812)
            + _shots([(K + "mine-arena-1280.webp", "A torch-lit mine arena", 1280, 720, [(K + "mine-arena-480.webp", 480), (K + "mine-arena-1280.webp", 1280)]),
                      (K + "operative-and-mutants-960.webp", "An operative facing mutants", 1774, 887, [(K + "operative-and-mutants-480.webp", 480), (K + "operative-and-mutants-960.webp", 960)]),
                      (K + "kyiv-university-district-1280.webp", "Kyiv's university district", 1280, 720, [(K + "kyiv-university-district-480.webp", 480), (K + "kyiv-university-district-1280.webp", 1280)])], ratio="r-16x9", grade=True))


def media_little_secrets():
    return (_plate(I + "little-secrets/hero-library.jpg", "A double-height library room in Little Secrets", 1600, 1066, "r-3x2", webp=[(I + "little-secrets/hero-library-900.webp", 900), (I + "little-secrets/hero-library-1600.webp", 1600)])
            + _shots([(I + "little-secrets/shot-playing.jpg", "Searching the Grand Reading Gallery", 900, 562, [(I + "little-secrets/shot-playing-900.webp", 900)]),
                      (I + "little-secrets/shot-conservatory.jpg", "The iron conservatory", 900, 600, [(I + "little-secrets/shot-conservatory-900.webp", 900)]),
                      (I + "little-secrets/shot-theatre.jpg", "The theatre balcony", 900, 600, [(I + "little-secrets/shot-theatre-900.webp", 900)])], ratio="r-3x2"))


def media_pose_runner():
    pr = I + "pose-runner/"
    return (f'<div class="tv">{H.pic(pr + "gameplay-neon-tokyo.jpg", "In-game: Neon Tokyo, cherry blossoms and lane blockers", 1200, 750, webp=[(pr + "gameplay-neon-tokyo-1200.webp", 1200)], sizes="(max-width: 900px) 92vw, 560px")}</div>'
            + _shots([(pr + "gameplay-phnom-penh-streets.jpg", "In-game: Phnom Penh Streets, dodging a fire obstacle", 1200, 750, [(pr + "gameplay-phnom-penh-streets-1200.webp", 1200)]),
                      (pr + "gameplay-jungle-ruins.jpg", "In-game: Jungle Ruins, temple statues and a monkey", 1200, 750, [(pr + "gameplay-jungle-ruins-1200.webp", 1200)]),
                      (pr + "gameplay-arctic-sprint.jpg", "In-game: Arctic Sprint, snowy cabins and pines", 1200, 750, [(pr + "gameplay-arctic-sprint-1200.webp", 1200)])]))


GAMES = {
    "final-stand": {
        "title": "Final Stand: Heart of the Grove", "short": "Final Stand", "href": "/finalstand/", "status": "beta",
        "line": "Hero defense for one to five players.",
        "tag": "Hero defense for one to five players",
        "paras": ["An ancient tree is the last thing standing between the grove and the dark. Pick a champion, master four skills, build your gear between waves and hold the line against bosses and commanders. Play solo, defend together with friends or face another team in versus."],
        "facts": [("2-5", "players in online co-op"), ("5v5", "team versus, same waves"), ("4", "solo difficulty tiers")],
        "platforms": "<strong>Platforms:</strong> iOS, Android, Windows and Mac. <strong>Status:</strong> in beta testing.",
        "buttons": wl("final-stand", "Join the beta") + '<a class="btn ghost" href="/finalstand/">Support and privacy</a>',
        "hero": (I + "final-stand/key-art.jpg", [(I + "final-stand/key-art-900.webp", 900), (I + "final-stand/key-art-1600.webp", 1600)], None, "Final Stand key art: heroes before the glowing ancient tree"),
        "card": (I + "final-stand/key-art.jpg", [(I + "final-stand/key-art-900.webp", 900)], "50% 50%"),
        "media": lambda: "",
    },
    "elemental-arena": {
        "title": "Elemental Arena", "short": "Elemental Arena", "href": "/arena/", "status": "award",
        "line": "Raise an elemental beast and battle by voice.",
        "tag": "Elemental creatures that fight by your voice",
        "paras": ["Create an elemental beast, then battle it by talking: say your plan, and an AI strategist and narrator call each round out loud. It runs on a palm-sized voice gadget with its own screen, mic and speaker, and in a web browser with no hardware at all.",
                  "Elemental Arena won the Robotics and Physical AI track at Agentic AI Build Week 2026 in Ho Chi Minh City."],
        "facts": [("7", "elements, from fire to poison"), ("25", "beast species"), ("1st", "Robotics and Physical AI track")],
        "platforms": "<strong>Platforms:</strong> voice puck and web browser. <strong>Status:</strong> private beta.",
        "buttons": f'<a class="btn" href="/arena/">Explore Elemental Arena {ARROW}</a><a class="btn ghost" href="/games/?wl=elemental-arena#waitlist">Request beta access</a>',
        "card": (A + "landing-top-1440.webp", None, "50% 30%"),
        "media": media_arena, "split": "wide-left",
    },
    "slicing-life": {
        "title": "Slicing Life", "short": "Slicing Life", "href": "/slicing-life/", "status": "live",
        "line": "Cut the shape. Dodge the rest.",
        "tag": "Cut the shape. Dodge the rest.",
        "paras": ["Run the edge, dive across the middle and slice off everything you do not need. Time it wrong and the hazards you were dodging take the run instead. A daily challenge puts the whole world on the same level, and endless mode keeps climbing past level 100."],
        "facts": [("100", "hand-tuned levels in ten acts"), ("16", "runners with their own powers"), ("10", "kinds of hazard to dodge")],
        "platforms": "<strong>Platforms:</strong> iOS and Android. <strong>Price:</strong> free to download.",
        "buttons": '<a class="btn ghost sm" href="/slicing-life/">Game page</a>',
        "card": ("/assets/feature-1024x500.png", [("/assets/feature-1024x500-1024.webp", 1024)], "50% 50%"),
        "media": media_slicing,
    },
    "springbound": {
        "title": "Springbound", "short": "Springbound", "href": "/games/#springbound", "status": "live",
        "line": "Aim, launch, land, climb.",
        "tag": "Leap through a luminous endless garden",
        "paras": ["A one-thumb platformer about timing. Aim your spring, launch, land clean on the next platform and see how far up the garden you can climb before a miss sends you back to the start."],
        "facts": [],
        "platforms": "<strong>Platforms:</strong> iOS now, Android coming. <strong>Price:</strong> free to download.",
        "buttons": "",
        "card": (I + "springbound/hero-feature-graphic.jpg", [(I + "springbound/hero-feature-graphic-900.webp", 900)], "50% 45%"),
        "media": media_springbound,
    },
    "krai": {
        "title": "K.R.A.I", "short": "K.R.A.I", "href": "/games/#krai", "status": "dev",
        "line": "Tactical MMORPG. Kyiv, 2126.",
        "tag": "Tactical MMORPG. Kyiv, 2126.",
        "paras": ["After an artificial-intelligence uprising, Kyiv survives behind its walls, rebuilt by its people. You are an operative: pack a kit, pick a route and a level of risk, fight mutants in short turn-based battles on a hex grid, and try to bring your loot home.",
                  "You plan your actions, then watch them play out, so you shoot where an enemy will be. Injuries to arms, legs and head change what you can do. Six professional factions share one economy of trade, crafting and conflict. Developed by Viacheslav Zhovtenko."],
        "facts": [("Hex", "predictive turn-based combat"), ("6", "professional factions"), ("20-40", "minute expeditions")],
        "platforms": "<strong>Platform:</strong> PC browser first. <strong>Status:</strong> in development, playtest not open to the public.",
        "buttons": wl("krai", "Join the waitlist"),
        "hero": (K + "kyiv-central-square.webp", [(K + "kyiv-central-square-900.webp", 900), (K + "kyiv-central-square-1600.webp", 1600)], None, "Isometric art of Kyiv's central square in 2126"),
        "card": (K + "kyiv-central-square-900.webp", None, "60% 50%"),
        "media": media_krai,
    },
    "little-secrets": {
        "title": "Little Secrets", "short": "Little Secrets", "href": "/games/#little-secrets", "status": "dev",
        "line": "A hidden-object mystery across 120 hand-built rooms.",
        "tag": "A hidden-object mystery",
        "paras": ["Stand in one room at a time, turn, zoom and search. Every room hides its own checklist of evidence among the clutter of someone's life, from a double-height library and an iron conservatory to an observatory dome, a theatre balcony and a train carriage."],
        "facts": [("120", "rooms in twelve collections"), ("720", "hidden finds to uncover"), ("80", "kinds of object to spot")],
        "platforms": "<strong>Platforms:</strong> iOS, Android and Mac. <strong>Status:</strong> in development.",
        "buttons": wl("little-secrets", "Get notified"),
        "card": (I + "little-secrets/hero-library.jpg", [(I + "little-secrets/hero-library-900.webp", 900)], "50% 60%"),
        "media": media_little_secrets,
    },
    "pose-runner": {
        "title": "Pose Runner", "short": "Pose Runner", "href": "/games/#pose-runner", "status": "dev",
        "line": "A TV runner you play with your whole body.",
        "tag": "Your body is the controller",
        "paras": ["A family runner on the big screen, controlled by a phone camera. Run on the spot, jump, duck, punch and lean to dodge obstacles together. Body tracking happens on the phone, so video never leaves it. Scan a code and up to four players are in."],
        "facts": [("4", "players at once"), ("5", "moves read from your body"), ("3", "modes: solo, co-op, versus")],
        "platforms": "<strong>Platforms:</strong> TV or laptop browser with a phone as the controller, Android TV. <strong>Status:</strong> in development.",
        "buttons": wl("pose-runner", "Get notified"),
        "card": (I + "pose-runner/gameplay-neon-tokyo.jpg", [(I + "pose-runner/gameplay-neon-tokyo-1200.webp", 1200)], "50% 50%"),
        "media": media_pose_runner,
    },
}
