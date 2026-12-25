"""EQ Plat Overlay: an always-on-top platinum guide and tracker for EverQuest.

Double-click to run on Windows (needs Python 3.8+ from python.org or the
Microsoft Store, nothing else). In game, type  /log on  and use windowed mode.

It only READS the log file EverQuest writes. It sends no keys or clicks, and
does not read game memory or change any game file.
"""
import glob
import json
import os
import re
import sys
import time
import tkinter as tk
from datetime import date, datetime, timedelta, timezone
from tkinter import filedialog, messagebox

# ---------------------------------------------------------------- guide data
# (name, zone keywords, min level, max level, style, what to do, what players said)
# Player notes are shown as "Forum: ..." unless the line starts with "Allakhazam:".
# Edit these freely. Aimed at a server in the Omens of War to Prophecy of Ro era.
SPOTS = [
    ("Steamfont Mountains", ["steamfont"], 20, 30, "Solo",
     "Kill brownies. Keep saltpeter, iron oxide and brownie parts for crafters.",
     ""),
    ("Upper Guk spiders", ["city of guk", "upper guk"], 20, 30, "Solo",
     "Spiders drop plenty of silk. Sell it to tailors, not a merchant.",
     "Suggested for silk on progression servers."),
    ("Permafrost goblins", ["permafrost"], 20, 30, "Solo",
     "Goblins with vendor loot. Bring weight-reducing bags and skip the cheapest drops.",
     "A few hundred plat every couple of hours at 21 to 26."),
    ("Southern Karana", ["southern plains of karana", "south karana", "splitpaw"], 20, 30, "Solo",
     "Aviaks for gems that jewelers buy. The gnolls at Splitpaw drop gems and fine steel.",
     "Allakhazam: One gnoll haul came to about 150 plat."),
    ("Rallic Packs", ["hollowshade", "shadeweaver"], 20, 35, "Craft",
     "Owlbear pelts from Hollowshade plus shadeling silk from Shadeweaver's. Sell the mats or sew the packs.",
     ""),
    ("Eastern Karana", ["eastern plains of karana", "east karana"], 20, 40, "Solo",
     "Spiders for vendor loot, cats for pelts. Later, giants, cyclops and griffon feathers.",
     ""),
    ("Shadeweaver skeletons", ["shadeweaver"], 20, 40, "Solo",
     "Skeletons can drop swirling shadows. Check that buyers still want them before you start.",
     "Allakhazam: About 1k an hour, selling at 35 to 50 plat each."),
    ("High Keep guards", ["high keep", "highkeep"], 25, 35, "Solo",
     "Fine steel swords to vendor. Killing guards costs faction, so think before using your main.",
     "About 5 plat a kill, with XP at 25 to 30."),
    ("Frontier Mountains giant fort", ["frontier mountains"], 26, 36, "Solo",
     "Giants drop coin and heavy weapons worth selling. Safer with a partner.",
     "Allakhazam: Common weapons sold to merchants for 12 to 35 plat."),
    ("Runnyeye", ["runnyeye"], 30, 40, "Solo",
     "Goblins with plenty of vendor loot. Sneak lets you sell inside the zone.",
     ""),
    ("Solusek's Eye", ["solusek's eye", "solusek`s eye"], 30, 40, "Solo",
     "Coin on most mobs, fine steel weapons and lots of named.",
     "Called very profitable. Mobs carry up to 2 plat each."),
    ("Everfrost giants", ["everfrost"], 30, 45, "Solo",
     "Giants outside Permafrost. Coin like hill giants, but few spawns.",
     "Allakhazam: About 50 plat a kill for a level 35 druid."),
    ("Crystal Caverns geonids", ["crystal caverns"], 30, 45, "Solo",
     "Geonids for coin and gems. Keep the velium for smiths. There is a bank at the bottom of the zone.",
     "Allakhazam: Almost 1k an hour in 2007."),
    ("Lavastorm basilisks", ["lavastorm"], 30, 50, "Solo",
     "Saltpeter and basilisk eggs. The stun is rough on melee.",
     ""),
    ("Ocean of Tears cyclops", ["ocean of tears"], 34, 70, "Solo",
     "Seafury island. Coin plus gems you can sell to players.",
     "Gornit, the island's hill giant, was one player's top pick from 34."),
    ("Marus Seru rockhoppers", ["marus seru"], 35, 50, "Solo",
     "Rockhopper hides for tailors. Usually quiet.",
     ""),
    ("Rathe hill giants", ["rathe mountains"], 35, 70, "Solo",
     "The classic raw coin camp: easy, but often contested. Killing nearby mobs can speed up giant spawns.",
     "Reports from 1k to 10k an hour. Several players call 10k unrealistic.\nAllakhazam: 1,100 plat in 2 hours at level 49, but another player got under 100 from 20 giants."),
    ("Gulf of Gunthak", ["gunthak"], 45, 55, "Solo",
     "Most kills drop a weapon to vendor, with no faction loss. Leave the fort to groups.",
     "Allakhazam: Weapons sell for 3 to 5 plat each."),
    ("Mines of Nurga", ["mines of nurga"], 45, 55, "Solo",
     "Goblins for coin, plus goblin skins and mineral salt to sell to players. Usually quiet.",
     "Allakhazam: About 150 plat an hour before selling the salt and skins."),
    ("Dulak's Harbor", ["dulak"], 48, 60, "Solo",
     "Pirates carry coin and weapons, with a gem now and then. Camp the boats and skip the caves. Save Iksar blood.",
     "Allakhazam: 4 to 9 plat a mob. One player made 6k in an hour in 2003, but gem drops were cut later."),
    ("Kael / Velketor's", ["kael drakkel", "velketor"], 50, 60, "Group",
     "Dungeon crawls for groups or well-geared soloers. Time a run before you commit.",
     ""),
    ("Chardok kennels", ["chardok"], 50, 60, "Group",
     "Lower Chardok around the kennels. Good XP while you loot.",
     "Named on the official forum as the best zone for cash drops."),
    ("Temple of Droga", ["temple of droga"], 50, 60, "Group",
     "Everything but the spiders drops coin. In the low 50s, start at the back near Nurga.",
     "Allakhazam: Up to 24 plat from one mob."),
    ("Crypt of Nadox", ["nadox"], 50, 65, "Solo",
     "Work the undead side and pull one at a time. Some mobs strip your buffs.",
     "Allakhazam: About 2 to 9 plat a kill."),
    ("The Hole", ["the hole", "ruins of old paineel"], 50, 70, "Group",
     "Undead and elementals. Quiet, with tradeable caster and priest gear.",
     "Picked for coin and XP at 60, and for its gem drops."),
    ("City of Mist", ["city of mist"], 50, 70, "Group",
     "Dense mobs with raw coin. A hard solo at 50.",
     "Allakhazam: The bridge near the zone line can be soloed. One player did it at 52."),
    ("Old Sebilis", ["sebilis"], 50, 70, "Group",
     "Better money than City of Mist, and harder. Bring a group.",
     ""),
    ("Acrylia Caverns", ["acrylia"], 50, 70, "Group",
     "Dungeon crawl. The Bloodpriest drops two acrylia swords, but both are lore, so carry one of each.",
     "About 10k in one to two hours at 70, two-boxed, plus Bazaar time."),
    ("Plane of Justice", ["plane of justice"], 60, 70, "Solo",
     "Diamonds and vendor loot deeper in. With the Forage skill, planar fruit sells to bakers.",
     "Allakhazam: Players disagree. One liked it for diamonds and 40 plat vendor loot, another found little near the entrance."),
    ("Plane of Innovation", ["plane of innovation"], 60, 70, "Solo",
     "Tinkering parts drop often. Foragers can also find clockwork grease.",
     ""),
    ("Plane of Valor", ["plane of valor"], 60, 70, "Group",
     "Hero parts sell most reliably. Valorium bricks move slowly.",
     ""),
    ("Bastion of Thunder", ["bastion of thunder", "torden"], 60, 70, "Group",
     "Jord and mephit meat for bakers. Named can drop ornate armor patterns.",
     ""),
    ("Plane of Nightmare", ["plane of nightmare"], 60, 70, "Group",
     "Hobgoblin cave for diamonds, nightmare iron and craft mats. The mats are slow to sell.",
     "Recommended from 65 for the hobgoblins' diamonds."),
    ("Drunder, Fortress of Zek", ["drunder"], 60, 70, "Group",
     "Tradeskill materials used in higher-end combines.",
     ""),
    ("Grimling Forest hall", ["grimling forest"], 60, 70, "Group",
     "Clear the main hall. It pairs well with an Acrylia Caverns run.",
     "1k to 2k an hour at 70, two-boxed."),
    ("Crypt of Decay", ["crypt of decay", "lxanvom"], 65, 70, "Group",
     "Diamonds and other gems, which hold value even at a merchant.",
     "Picked in two threads, one of them for its diamonds."),
    ("Plane of Fire", ["plane of fire", "doomfire"], 65, 70, "Group",
     "Lots of gems, plus molten ore for tinkers. You need Elemental Planes access.",
     "Called easy, with a lot of gem drops."),
    ("Dranik's Scar / Bloodfields", ["dranik's scar", "dranik`s scar", "bloodfields"], 65, 70, "Group",
     "Diamonds and some rare craft drops. Watch for rare augments too.",
     "Rated fair for diamonds."),
    ("Nobles' Causeway", ["nobles' causeway", "nobles` causeway", "noble's causeway"], 65, 70, "Group",
     "Muramite runes, plus dragorn that can drop diamonds, blue diamonds and black sapphires.",
     "Allakhazam: Gems come from its drop list. Players report the runes."),
    ("Sebilis Spore King", ["sebilis"], 68, 70, "Solo",
     "30 minute respawn with two bodyguards, often a placeholder. Drops the fungus tunic and staff.",
     "Said to top 10k an hour in 2005. Check tunic prices first."),
    ("Cazic Thule sewers", ["cazic"], 68, 70, "Solo",
     "Rare spell components near the swirling red mass. Hold the first five rooms.",
     "One component about every 4 hours, for a cleric."),
    ("Wall of Slaughter", ["wall of slaughter"], 68, 70, "Group",
     "Several camps in one zone. The southern wall is easier for weaker groups.",
     "On an official forum list for around 70."),
    ("Ruined City of Dranik", ["city of dranik"], 68, 70, "Group",
     "Vendor loot, with less competition than Wall of Slaughter.",
     "A 2005 favorite for group farming."),
    ("Creator missions", [], 68, 70, "Group",
     "Dragons of Norrath group missions. Sell the crystals you earn to players.",
     "40 crystals a run, about 200 plat each in 2005."),
]

SELL = [
    ("Sell to players", [
        "Cultural ore, pelts and silk. Almost any mob can drop them.",
        "Muramite runes and tradeable gear from Omens of War named.",
        "Ornate armor patterns. Silk and leather helm or boots are worth far less.",
        "Hero parts, tinkering parts and baking meats from the Planes.",
        "Gems, if buyers beat the merchant price.",
        "Stacks of craft junk a merchant buys for copper. Forum players sell these through /barter.",
    ]),
    ("Before you price it", [
        "Search the item in /bazaar and look at several sellers.",
        "Demand shifts weekly, so check again before a long farm.",
        "Check /barter for buyers. Alt+Shift+left-click an item to search for it.",
    ]),
    ("Sell to a merchant", [
        "Anything that has sat on your trader for a week.",
        "Heavy, low-value loot. Do it before your bags fill up.",
    ]),
]

ROUTINE = [
    ("Watch for a Resource Hunter bonus",
     "Zone bonuses reroll at midnight Pacific. Entering a boosted zone shows a hint. Coin and loot are the ones to chase."),
    ("Check /bazaar and /barter prices", "Pick today's target from what is selling."),
    ("Empty your bags", "Every free slot is loot you can carry back."),
    ("Farm one spot for 30 minutes", "Press Reset on Track first, for a clean number."),
    ("Try a second spot and compare", "Track lists plat per hour for each zone."),
    ("Vendor the junk", "Merchant sales count toward your rate."),
    ("Put the good drops on your trader", "Leave it up while you are away."),
]

UNLOCKS = [  # official Fangbreaker schedule
    (date(2027, 2, 4), "The Serpent's Spine"),
    (date(2027, 4, 29), "The Buried Sea"),
    (date(2027, 6, 24), "Secrets of Faydwer"),
    (date(2027, 9, 16), "Seeds of Destruction"),
    (date(2027, 12, 9), "Underfoot"),
]
GOALS = [500, 1000, 2500, 5000, 10000, 25000, 50000, 100000, 250000, 500000, 1000000]

# --------------------------------------------------------------- log parsing
COIN = {"platinum": 1.0, "gold": 0.1, "silver": 0.01, "copper": 0.001}
_AMT = r"((?:[\d,]+ (?:platinum|gold|silver|copper)(?:, and |, | and | )?)+)"
RE_LINE = re.compile(r"^\[([^\]]+)\] (.*)$")
RE_RECV = re.compile(r"^You receive " + _AMT + r"\s*(.*)$")
RE_GIVE = re.compile(r"^You give " + _AMT + r"\s*to (.+?)\.?$")
RE_BAZ = re.compile(r"^(\w+) purchased (\d+) (.+?) for \(\s*([^)]*)\)")
RE_ZONE = re.compile(r"^You have entered (?!an area|an Arena)(.+?)\.$")


def coins(text):
    return sum(int(n.replace(",", "")) * COIN[c]
               for n, c in re.findall(r"([\d,]+) (platinum|gold|silver|copper)", text))


def parse(line):
    """Return (kind, amount, label, stamp) or None."""
    m = RE_LINE.match(line.strip())
    if not m:
        return None
    stamp, msg = m.groups()
    m = RE_RECV.match(msg)
    if m:
        amount, rest = coins(m.group(1)), m.group(2)
        if rest.startswith("from the corpse"):
            return "loot", amount, "Corpse", stamp
        if rest.startswith("as your split"):
            return "split", amount, "Group split", stamp
        sold = re.match(r"from .+? for (?:the )?(.+?)(?:\(s\))?\.?$", rest)
        if sold:
            return "sold", amount, sold.group(1), stamp
        return "other", amount, rest.rstrip(".") or "Coin", stamp
    m = RE_GIVE.match(msg)
    if m:
        return "spent", coins(m.group(1)), m.group(2), stamp
    m = RE_BAZ.match(msg)
    if m:
        unit = {"p": 1.0, "g": 0.1, "s": 0.01, "c": 0.001}
        amount = sum(int(n.replace(",", "")) * unit[u]
                     for n, u in re.findall(r"([\d,]+)\s*([pgsc])", m.group(4)))
        return "bazaar", amount, m.group(3), stamp
    m = RE_ZONE.match(msg)
    if m:
        return "zone", 0, m.group(1), stamp
    return None


class Session:
    def __init__(self, zone=None):
        self.zone = zone
        self.paused = False
        self.reset()

    def reset(self):
        self.seconds = 0.0
        self.by = {"loot": 0.0, "sold": 0.0, "bazaar": 0.0, "other": 0.0, "spent": 0.0}
        self.zones = {}
        self.feed = []
        self.last_loot = None
        self.loot_zone = None

    @property
    def earned(self):
        return sum(v for k, v in self.by.items() if k != "spent")

    @property
    def rate(self):
        # Under a minute the number would swing wildly, so hold it back.
        return self.earned / self.seconds * 3600 if self.seconds >= 60 else None

    def tick(self, dt):
        if self.paused:
            return
        self.seconds += dt
        if self.zone:
            self.zones.setdefault(self.zone, [0.0, 0.0])[0] += dt

    def add(self, event):
        kind, amount, label, stamp = event
        if kind == "zone":
            self.zone = label
            return
        if self.paused:
            return
        if kind == "split":
            # Auto-split can log the whole pile and then your share: keep the share.
            if self.last_loot and self.last_loot[0] == stamp and amount < self.last_loot[1]:
                self._income("loot", -self.last_loot[1])
                if self.feed and self.feed[0][0] == "loot":
                    self.feed.pop(0)
            self.last_loot = None
            kind = "loot"
        elif kind == "loot":
            self.last_loot = (stamp, amount)
        if kind == "spent":
            self.by["spent"] += amount
        else:
            self._income(kind, amount)
        self.feed.insert(0, (kind, amount, label))
        del self.feed[30:]

    def _income(self, kind, amount):
        self.by[kind] += amount
        if kind == "loot":
            self.loot_zone = self.zone
        # Merchant sales in town belong to the zone you last looted in.
        # Bazaar sales can be days old, so they belong to no zone.
        zone = (self.loot_zone or self.zone) if kind == "sold" else self.zone
        if zone and kind != "bazaar":
            self.zones.setdefault(zone, [0.0, 0.0])[1] += amount


class LogTail:
    """Follow the newest eqlog_*.txt in a folder, reading only new lines."""

    def __init__(self, folder=None):
        self.folder, self.path, self.pos, self.buf, self.checked = folder, None, 0, b"", 0.0

    @staticmethod
    def find_folder():
        public = os.environ.get("PUBLIC", r"C:\Users\Public")
        steam = os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
                             "Steam", "steamapps", "common")
        spots = [os.path.join(public, "Daybreak Game Company", "Installed Games", "EverQuest"),
                 os.path.join(public, "Sony Online Entertainment", "Installed Games", "EverQuest"),
                 os.path.join(steam, "EverQuest F2P"), os.path.join(steam, "EverQuest"),
                 r"C:\EverQuest", r"D:\EverQuest"]
        for s in spots:
            if glob.glob(os.path.join(s, "Logs", "eqlog_*.txt")):
                return os.path.join(s, "Logs")
        return None

    @property
    def who(self):
        m = re.match(r"eqlog_(.+?)_(.+)\.txt$", os.path.basename(self.path or ""), re.I)
        return "%s on %s" % (m.group(1), m.group(2).capitalize()) if m else ""

    def poll(self):
        out = []
        now = time.monotonic()
        if self.folder and (self.path is None or now - self.checked > 5):
            self.checked = now
            files = glob.glob(os.path.join(self.folder, "eqlog_*.txt"))
            if files:
                newest = max(files, key=lambda p: os.stat(p).st_mtime)
                if newest != self.path:
                    out += self._open(newest)
        if not self.path:
            return out
        size = os.path.getsize(self.path)
        if size < self.pos:            # log was cleared or replaced
            self.pos, self.buf = 0, b""
        if size > self.pos:
            with open(self.path, "rb") as f:
                f.seek(self.pos)
                data = f.read(size - self.pos)
            self.pos += len(data)
            lines = (self.buf + data).split(b"\n")
            self.buf = lines.pop()
            out += [e for e in (parse(x.decode("utf-8", "replace")) for x in lines) if e]
        return out

    def _open(self, path):
        """Start at the end; look back only to learn the current zone."""
        self.path, self.buf = path, b""
        self.pos = os.path.getsize(path)
        with open(path, "rb") as f:
            f.seek(max(0, self.pos - 2000000))
            tail = f.read(min(self.pos, 2000000)).decode("utf-8", "replace")
        zones = [e for e in map(parse, tail.splitlines()) if e and e[0] == "zone"]
        return zones[-1:]


# ------------------------------------------------------------------ settings
def settings_path():
    base = os.environ.get("APPDATA") or os.path.expanduser("~/.config")
    return os.path.join(base, "EQPlatOverlay", "settings.json")


def load_settings():
    base = {"x": 40, "y": 80, "alpha": 0.92, "level": 50, "style": "All", "goal": 10000,
            "folder": None, "day": "", "done": []}
    try:
        with open(settings_path(), encoding="utf-8") as f:
            base.update(json.load(f))
    except (OSError, ValueError):
        pass
    return base


def pacific_day():
    # Bonus day rolls at midnight Pacific. US rule: DST from 2nd Sun Mar to 1st Sun Nov.
    u = datetime.now(timezone.utc).replace(tzinfo=None)
    mar, nov = datetime(u.year, 3, 8, 10), datetime(u.year, 11, 1, 9)
    start = mar + timedelta(days=(6 - mar.weekday()) % 7)
    end = nov + timedelta(days=(6 - nov.weekday()) % 7)
    return (u - timedelta(hours=7 if start <= u < end else 8)).date()


# ------------------------------------------------------------------------ UI
BG, PANEL, LINE = "#12161c", "#1c222b", "#343e4c"
TEXT, DIM, PLAT = "#e6ebf2", "#9ba8b9", "#c9d8ee"
GAIN, SPEND, HERE = "#8ed3a4", "#e59a86", "#26394a"
SANS = "Segoe UI" if os.name == "nt" else "DejaVu Sans"


def pp(v):
    if v is None:
        return "\u2013"
    return "{:,.0f}".format(v) if abs(v) >= 100 else "{:,.1f}".format(v)


def clock(s):
    s = int(s)
    return "%d:%02d:%02d" % (s // 3600, s // 60 % 60, s % 60)


class Overlay:
    def __init__(self, log_folder=None):
        self.cfg = load_settings()
        self.root = r = tk.Tk()
        r.title("EQ Plat Overlay")
        r.withdraw()
        self.k = max(1.0, r.winfo_fpixels("1i") / 96.0)
        r.configure(bg=LINE)
        r.overrideredirect(True)
        r.attributes("-topmost", True)
        r.attributes("-alpha", self.cfg["alpha"])
        self.W, self.H = self.px(350), self.px(470)
        self.tail = LogTail(log_folder or self.cfg["folder"] or LogTail.find_folder())
        self.s = Session()
        self.compact, self.tab, self.last = False, "Track", time.monotonic()
        self.shell = tk.Frame(r, bg=BG)
        self.shell.pack(fill="both", expand=True, padx=1, pady=1)
        self._header()
        self.body = tk.Frame(self.shell, bg=BG)
        self.body.pack(fill="both", expand=True)
        self.show("Track")
        self.place()
        r.deiconify()
        self.loop()

    # -- small helpers
    def px(self, n):
        return int(round(n * self.k))

    def font(self, size, bold=False):
        return (SANS, size, "bold") if bold else (SANS, size)

    def label(self, parent, text="", size=9, fg=TEXT, bold=False, wrap=None, **kw):
        kw.setdefault("bg", parent["bg"])
        w = tk.Label(parent, text=text, fg=fg, font=self.font(size, bold), justify="left",
                     anchor="w", bd=0, padx=0, pady=0, **kw)
        if wrap:
            w.configure(wraplength=self.px(wrap))
        return w

    def button(self, parent, text, cmd, fg=TEXT, bg=PANEL, size=9, padx=8, pady=3, bold=False):
        b = tk.Label(parent, text=text, fg=fg, bg=bg, font=self.font(size, bold),
                     padx=self.px(padx), pady=self.px(pady), cursor="hand2")
        b.bind("<Button-1>", lambda e: cmd())
        b.bind("<Enter>", lambda e: b.configure(bg=LINE))
        b.bind("<Leave>", lambda e: b.configure(bg=bg))
        return b

    def place(self):
        r = self.root
        h = self.bar.winfo_reqheight() + 2 if self.compact else self.H
        sw, sh = r.winfo_screenwidth(), r.winfo_screenheight()
        x, y = int(self.cfg["x"]), int(self.cfg["y"])
        if os.name != "nt":
            x = max(0, min(x, sw - self.W))
        else:  # allow monitors left of or beyond the main one, but never lose the bar
            vx, vy, vw, vh = self.desktop()
            x = max(vx, min(x, vx + vw - self.W))
            sh = vy + vh
        y = max(0 if os.name != "nt" else vy, min(y, sh - self.px(40)))
        r.geometry("%dx%d%+d%+d" % (self.W, h, x, y))

    @staticmethod
    def desktop():
        import ctypes
        g = ctypes.windll.user32.GetSystemMetrics
        return g(76), g(77), g(78), g(79)

    def save(self):
        self.cfg.update(x=self.root.winfo_x(), y=self.root.winfo_y())
        try:
            os.makedirs(os.path.dirname(settings_path()), exist_ok=True)
            with open(settings_path(), "w", encoding="utf-8") as f:
                json.dump(self.cfg, f)
        except OSError:
            pass

    # -- header
    def _header(self):
        self.bar = bar = tk.Frame(self.shell, bg=PANEL)
        bar.pack(fill="x")
        self.title = self.label(bar, "Plat Overlay", 10, PLAT, True)
        self.title.pack(side="left", padx=self.px(10), pady=self.px(6))
        self.button(bar, "\u00d7", self.quit, size=11, padx=9).pack(side="right")
        self.min_btn = self.button(bar, "\u2013", self.toggle, size=11, padx=9)
        self.min_btn.pack(side="right")
        self.button(bar, "\u25d0", self.fade, size=10, padx=8).pack(side="right")
        for w in (bar, self.title):
            w.bind("<Button-1>", self.grab)
            w.bind("<B1-Motion>", self.drag)
            w.bind("<ButtonRelease-1>", lambda e: self.save())
            w.bind("<Double-Button-1>", lambda e: self.toggle())
        self.tabs = tk.Frame(self.shell, bg=BG)
        self.tabs.pack(fill="x")

    def grab(self, e):
        self.off = (e.x_root - self.root.winfo_x(), e.y_root - self.root.winfo_y())

    def drag(self, e):
        self.root.geometry("%+d%+d" % (e.x_root - self.off[0], e.y_root - self.off[1]))

    def fade(self):
        steps = [1.0, 0.92, 0.8, 0.65, 0.5]
        now = min(range(len(steps)), key=lambda i: abs(steps[i] - self.cfg["alpha"]))
        self.cfg["alpha"] = steps[(now + 1) % len(steps)]
        self.root.attributes("-alpha", self.cfg["alpha"])
        self.save()

    def toggle(self):
        self.save()
        self.compact = not self.compact
        if self.compact:
            self.tabs.pack_forget()
            self.body.pack_forget()
        else:
            self.tabs.pack(fill="x")
            self.body.pack(fill="both", expand=True)
        self.min_btn.configure(text="+" if self.compact else "\u2013")
        self.refresh()
        self.root.update_idletasks()
        self.place()

    def quit(self):
        self.save()
        self.root.destroy()

    # -- tabs
    def show(self, name):
        self.tab = name
        for w in self.tabs.winfo_children() + self.body.winfo_children():
            w.destroy()
        for t in ("Track", "Farm", "Sell", "Routine"):
            on = t == name
            cell = tk.Frame(self.tabs, bg=BG)
            cell.pack(side="left", expand=True, fill="x")
            self.button(cell, t, lambda t=t: self.show(t), fg=PLAT if on else DIM, bg=BG,
                        bold=on, pady=5).pack(fill="x")
            tk.Frame(cell, bg=PLAT if on else LINE, height=self.px(2)).pack(fill="x")
        getattr(self, "tab_" + name.lower())()
        self.refresh()

    def scroller(self):
        wrap = tk.Frame(self.body, bg=BG)
        wrap.pack(fill="both", expand=True)
        cv = tk.Canvas(wrap, bg=BG, highlightthickness=0, bd=0)
        rail = tk.Canvas(wrap, bg=BG, width=self.px(6), highlightthickness=0, bd=0)
        rail.pack(side="right", fill="y", padx=self.px(2))
        cv.pack(side="left", fill="both", expand=True)
        inner = tk.Frame(cv, bg=BG)
        win = cv.create_window(0, 0, window=inner, anchor="nw")

        def thumb(a, b):
            rail.delete("all")
            if float(b) - float(a) < 0.999:
                h = rail.winfo_height()
                rail.create_rectangle(0, float(a) * h, self.px(6), float(b) * h, fill=LINE, width=0)

        def jump(e):
            a, b = cv.yview()
            cv.yview_moveto(e.y / max(1, rail.winfo_height()) - (b - a) / 2)

        def wheel(step):
            a, b = cv.yview()
            if b - a < 0.999:
                cv.yview_scroll(step, "units")

        cv.configure(yscrollcommand=thumb, yscrollincrement=self.px(24))
        rail.bind("<Button-1>", jump)
        rail.bind("<B1-Motion>", jump)
        inner.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
        cv.bind("<Configure>", lambda e: cv.itemconfigure(win, width=e.width))
        self.root.bind_all("<MouseWheel>", lambda e: cv.winfo_exists() and wheel(-2 if e.delta > 0 else 2))
        self.root.bind_all("<Button-4>", lambda e: cv.winfo_exists() and wheel(-2))
        self.root.bind_all("<Button-5>", lambda e: cv.winfo_exists() and wheel(2))
        return inner

    # -- Track
    def tab_track(self):
        p = self.px
        b = self.body
        top = tk.Frame(b, bg=BG)
        top.pack(fill="x", padx=p(12), pady=(p(10), 0))
        self.v_rate = self.label(top, "", 24, PLAT, True)
        self.v_rate.pack(side="left")
        self.label(top, "plat per hour", 9, DIM).pack(side="left", padx=p(8), pady=(p(12), 0))
        self.v_where = self.label(b, "", 9, DIM, wrap=320)
        self.v_where.pack(fill="x", padx=p(12))

        nums = tk.Frame(b, bg=PANEL)
        nums.pack(fill="x", padx=p(12), pady=p(8))
        self.v_num = {}
        cells = [("earned", "Earned"), ("time", "Time"), ("spent", "Spent"),
                 ("loot", "Coin looted"), ("sold", "Merchant"), ("bazaar", "Bazaar")]
        for i, (key, name) in enumerate(cells):
            c = tk.Frame(nums, bg=PANEL)
            c.grid(row=i // 3, column=i % 3, sticky="ew", padx=p(9), pady=p(5))
            nums.columnconfigure(i % 3, weight=1, uniform="n")
            self.label(c, name, 8, DIM).pack(fill="x")
            self.v_num[key] = self.label(c, "", 10, TEXT, True)
            self.v_num[key].pack(fill="x")

        g = tk.Frame(b, bg=BG)
        g.pack(fill="x", padx=p(12))
        self.v_goal = self.label(g, "", 9)
        self.v_goal.pack(side="left")
        self.button(g, "+", lambda: self.goal(1), padx=7, pady=1).pack(side="right")
        self.button(g, "\u2013", lambda: self.goal(-1), padx=7, pady=1).pack(side="right", padx=p(3))
        self.v_bar = tk.Canvas(b, bg=PANEL, height=p(6), highlightthickness=0, bd=0)
        self.v_bar.pack(fill="x", padx=p(12), pady=(p(4), p(8)))

        # Pack the button row before the list, so a long list can never push it off.
        row = tk.Frame(b, bg=BG)
        row.pack(side="bottom", fill="x", padx=p(12), pady=p(8))
        self.v_pause = self.button(row, "", self.pause)
        self.v_pause.pack(side="left")
        self.button(row, "Reset", self.reset).pack(side="left", padx=p(6))
        self.button(row, "Choose log", self.choose).pack(side="right")
        self.v_list = tk.Frame(b, bg=BG)
        self.v_list.pack(fill="both", expand=True, padx=p(12))
        self.list_key = None

    def goal(self, step):
        i = min(range(len(GOALS)), key=lambda i: abs(GOALS[i] - self.cfg["goal"]))
        self.cfg["goal"] = GOALS[max(0, min(len(GOALS) - 1, i + step))]
        self.save()
        self.refresh()

    def pause(self):
        self.s.paused = not self.s.paused
        self.refresh()

    def reset(self):
        self.s.reset()
        self.refresh()

    def choose(self):
        path = filedialog.askopenfilename(
            parent=self.root, title="Pick any eqlog file in EverQuest's Logs folder",
            filetypes=[("EverQuest logs", "eqlog_*.txt"), ("Text files", "*.txt")])
        if path:
            self.cfg["folder"] = os.path.dirname(path)
            self.tail = LogTail(self.cfg["folder"])
            self.s = Session()
            self.save()
            self.refresh()

    def draw_track(self):
        s, p = self.s, self.px
        self.v_rate.configure(text=pp(s.rate))
        if not self.tail.path:
            where, fg = "No log found. Type /log on in game, then press Choose log.", SPEND
        else:
            where = self.tail.who + (", " + s.zone if s.zone else "")
            fg = DIM
        self.v_where.configure(text=where, fg=fg)
        vals = dict(s.by, earned=s.earned)
        for key, w in self.v_num.items():
            w.configure(text=clock(s.seconds) if key == "time" else pp(vals[key]))
        goal, left = self.cfg["goal"], max(0, self.cfg["goal"] - s.earned)
        text = "Goal {:,}".format(goal)
        if not left:
            text += "  reached"
        elif s.rate:
            text += "  about %s to go" % self.span(left / s.rate * 60)
        self.v_goal.configure(text=text)
        self.v_bar.delete("all")
        w = self.v_bar.winfo_width() * min(1, s.earned / goal)
        self.v_bar.create_rectangle(0, 0, w, p(6), fill=GAIN, width=0)
        self.v_pause.configure(text="Resume" if s.paused else "Pause")

        zones = sorted(((v[1] / v[0] * 3600, z) for z, v in s.zones.items()
                        if v[0] >= 60 and v[1] > 0), reverse=True)[:3]
        key = (tuple(s.feed[:3]), len(s.feed), s.earned, tuple((z, pp(r)) for r, z in zones))
        if key == self.list_key:
            return
        self.list_key = key
        for c in self.v_list.winfo_children():
            c.destroy()
        if zones:
            self.label(self.v_list, "Best zones, plat per hour", 8, DIM).pack(fill="x")
            for rate, z in zones:
                self.line(z, pp(rate), PLAT)
        self.label(self.v_list, "Latest", 8, DIM).pack(fill="x", pady=(p(5) if zones else 0, 0))
        if not s.feed:
            self.label(self.v_list, "Loot a corpse or sell something, and it shows up here.",
                       9, DIM, wrap=320).pack(fill="x")
        for kind, amount, name in s.feed[:3]:
            out = kind == "spent"
            self.line(name, ("-" if out else "+") + pp(amount), SPEND if out else GAIN)

    def line(self, left, right, fg):
        f = tk.Frame(self.v_list, bg=BG)
        f.pack(fill="x")
        self.label(f, right, 9, fg, True).pack(side="right")
        self.label(f, left if len(left) < 36 else left[:34] + "\u2026", 9).pack(side="left")

    @staticmethod
    def span(minutes):
        m = int(minutes) + 1
        return "%d min" % m if m < 60 else "%d h %02d min" % (m // 60, m % 60)

    # -- Farm
    def tab_farm(self):
        p = self.px
        f = tk.Frame(self.body, bg=BG)
        f.pack(fill="x", padx=p(12), pady=p(8))
        self.label(f, "Level", 9, DIM).pack(side="left")
        for text, step in (("\u2013", -5), (str(self.cfg["level"]), 0), ("+", 5)):
            if step:
                self.button(f, text, lambda d=step: self.level(d), padx=7, pady=1).pack(side="left", padx=p(4))
            else:
                self.label(f, text, 11, PLAT, True).pack(side="left", padx=p(3))
        for st in ("Forum", "Group", "Solo", "All"):
            on = self.cfg["style"] == st
            self.button(f, st, lambda st=st: self.style(st), fg=BG if on else DIM,
                        bg=PLAT if on else PANEL, pady=1).pack(side="right", padx=(p(3), 0))
        box = self.scroller()
        lv, st = self.cfg["level"], self.cfg["style"]
        zone = (self.s.zone or "").lower()
        self.farm_zone = zone
        hits = [x for x in SPOTS if x[2] <= lv <= x[3]
                and (st == "All" or x[4] == st or (st == "Forum" and x[6]) or (st == "Solo" and x[4] == "Craft"))]
        hits.sort(key=lambda x: (not any(k in zone for k in x[1]), -x[2]))
        for name, keys, lo, hi, kind, tip, note in hits:
            here = any(k in zone for k in keys)
            bg = HERE if here else PANEL
            c = tk.Frame(box, bg=bg)
            c.pack(fill="x", padx=(p(12), p(4)), pady=(0, p(6)))
            h = tk.Frame(c, bg=bg)
            h.pack(fill="x", padx=p(9), pady=(p(6), 0))
            self.label(h, name, 10, PLAT, True).pack(side="left")
            self.label(h, ("You are here  " if here else "") + "%s %d\u2013%d" % (kind, lo, hi),
                       8, GAIN if here else DIM).pack(side="right")
            self.label(c, tip, 9, wrap=300).pack(fill="x", padx=p(9), pady=(p(1), p(3 if note else 7)))
            lines = note.split("\n") if note else []
            for j, said in enumerate(lines):
                if not said.startswith("Allakhazam:"):
                    said = "Forum: " + said
                self.label(c, said, 9, DIM, wrap=300).pack(
                    fill="x", padx=p(9), pady=(0, p(7 if j == len(lines) - 1 else 2)))
        if not hits:
            self.label(box, "No %s spots listed at level %d. Try All or another level." % (st.lower(), lv),
                       9, DIM, wrap=300).pack(fill="x", padx=p(12))
        self.label(box, "Level ranges are a guide, and player numbers are mostly old or from other servers. Your own plat per hour on Track is the real test.",
                   8, DIM, wrap=305).pack(fill="x", padx=p(12), pady=(p(2), p(10)))

    def level(self, d):
        self.cfg["level"] = max(20, min(70, self.cfg["level"] + d))
        self.save()
        self.show("Farm")

    def style(self, st):
        self.cfg["style"] = st
        self.save()
        self.show("Farm")

    # -- Sell
    def tab_sell(self):
        p = self.px
        box = self.scroller()
        for i, (head, items) in enumerate(SELL):
            self.label(box, head, 10, PLAT, True).pack(fill="x", padx=p(12), pady=(p(10 if i == 0 else 8), p(3)))
            c = tk.Frame(box, bg=PANEL)
            c.pack(fill="x", padx=(p(12), p(4)))
            for j, t in enumerate(items):
                self.label(c, t, 9, wrap=300).pack(fill="x", padx=p(9), pady=(p(6), p(6 if j == len(items) - 1 else 0)))
        tk.Frame(box, bg=BG, height=p(10)).pack()

    # -- Routine
    def tab_routine(self):
        p = self.px
        today = pacific_day()
        if self.cfg["day"] != today.isoformat():
            self.cfg.update(day=today.isoformat(), done=[])
        box = self.scroller()
        self.label(box, "Clears at midnight Pacific", 8, DIM).pack(fill="x", padx=p(12), pady=(p(9), p(4)))
        for i, (name, tip) in enumerate(ROUTINE):
            done = i in self.cfg["done"]
            c = tk.Frame(box, bg=PANEL, cursor="hand2")
            c.pack(fill="x", padx=(p(12), p(4)), pady=(0, p(5)))
            t = tk.Canvas(c, width=p(14), height=p(14), bg=GAIN if done else PANEL,
                          highlightthickness=1, highlightbackground=GAIN if done else DIM, bd=0)
            if done:
                t.create_line(p(4), p(8), p(7), p(11), p(12), p(5), fill=BG, width=p(2))
            t.pack(side="left", anchor="n", padx=(p(9), p(8)), pady=p(8))
            words = tk.Frame(c, bg=PANEL)
            words.pack(side="left", fill="x", expand=True, pady=p(6))
            a = self.label(words, name, 9, DIM if done else TEXT, True, wrap=270)
            a.pack(fill="x")
            kids = [c, t, words, a]
            if not done:
                d = self.label(words, tip, 9, DIM, wrap=270)
                d.pack(fill="x")
                kids.append(d)
            for w in kids:
                w.bind("<Button-1>", lambda e, i=i: self.check(i))
        nxt = next(((d, n) for d, n in UNLOCKS if d >= today), None)
        if nxt:
            days = (nxt[0] - today).days
            when = "today" if days == 0 else "in %d day%s" % (days, "" if days == 1 else "s")
            self.label(box, "%s opens on Fangbreaker %s (%s %d, %d). Recheck prices then, because demand can shift."
                       % (nxt[1], when, nxt[0].strftime("%b"), nxt[0].day, nxt[0].year), 9, DIM, wrap=305
                       ).pack(fill="x", padx=p(12), pady=(p(4), p(12)))

    def check(self, i):
        d = self.cfg["done"]
        d.remove(i) if i in d else d.append(i)
        self.save()
        self.show("Routine")

    # -- heartbeat
    def refresh(self):
        self.title.configure(text="%s pp/hr   %s earned" % (pp(self.s.rate), pp(self.s.earned))
                             if self.compact else "Plat Overlay")
        if self.compact:
            return
        if self.tab == "Track":
            self.draw_track()
        elif self.tab == "Farm" and (self.s.zone or "").lower() != self.farm_zone:
            self.show("Farm")
        elif self.tab == "Routine" and self.cfg["day"] != pacific_day().isoformat():
            self.show("Routine")

    def loop(self):
        now = time.monotonic()
        dt, self.last = now - self.last, now
        try:
            before = self.tail.path
            events = self.tail.poll()
            # Only count time while a log is being followed. A long gap means the PC slept.
            if before and dt < 30:
                self.s.tick(dt)
            for e in events:
                self.s.add(e)
        except OSError:
            pass
        self.refresh()
        self.root.attributes("-topmost", True)
        self.root.after(1000, self.loop)


def main():
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (OSError, AttributeError):
            pass
    try:
        Overlay(sys.argv[1] if len(sys.argv) > 1 else None).root.mainloop()
    except Exception as e:  # a .pyw has no console, so say what went wrong
        messagebox.showerror("EQ Plat Overlay", "The overlay stopped:\n\n%r" % e)
        raise


if __name__ == "__main__":
    main()
