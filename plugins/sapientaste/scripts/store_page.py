#!/usr/bin/env python3
"""store_page.py: puts the App Store check on one page and writes the notes for Apple's reviewer.

  store_page.py <project> note <rule>[/fix|/question] <what> "<why, or what you saw>"
        one place only: add  --at <file>:<line>  (as printed, more than once if needed) to wrong or leave
        what:  ok        looked at it in the running app (or thought it through): nothing wrong
               fix       it is wrong: goes to Fix first          question  Apple may ask about it
               wrong     the checker was wrong: say why          leave     the person wants to leave it as it is
  store_page.py <project> answer <question> yes|no|unsure          the person's own answer, never a guess
  store_page.py <project> fact <name> "<text>"                     for the review notes. Names:
               about · test1 · test2 · test3 · login (none|optional|needed) · buy · delete · new · extra
  store_page.py <project> page                                     writes report.html and review-notes.md
  store_page.py <project> rejected "<Apple's message>"             what it means, what was found, and a reply to fill in
                                                                   (or: rejected --file message.txt)

Everything goes into <project>/.sapientaste/. The app's own files are never changed. No internet, no account, no installs.
Exit code: 0 = done, 1 = done and something is in "Fix first", 2 = could not do it (the message says why).
"""
import datetime, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import store_check as sc

FACTS = {"about": "what the app is, in one sentence", "test1": "first step to try the main thing", "test2": "second step", "test3": "third step",
         "login": "none, optional or needed", "buy": "where the plans and Restore are", "delete": "where to delete the account", "new": "each new feature in this version, for an update", "extra": "anything unusual the reviewer should know"}
SECRET = re.compile(r"\bpass(word|code|wd)?\b\s*(is|[:=])|\b(api|secret)[ _-]?key\b\s*(is|[:=])|\bsk-[A-Za-z0-9_-]{8,}", re.I)
PAGE = "https://developer.apple.com/app-store/review/guidelines/"


def stop(msg):
    print(msg); sys.exit(2)


class Store:
    def __init__(self, root):
        self.root, self.dir = root, os.path.join(root, ".sapientaste")
        self.file, self.out = os.path.join(self.dir, "app-store.json"), os.path.join(self.dir, "app-store")
        self.d = dict(notes={}, places=[], answers={}, facts={})
        if os.path.exists(self.file):
            try:
                self.d.update(json.load(open(self.file, encoding="utf-8")))
            except ValueError:
                stop("%s can't be read. Fix or rename it, then run this again." % self.file)

    def save(self):
        os.makedirs(self.dir, exist_ok=True)
        with open(self.file, "w", encoding="utf-8") as f:
            json.dump(self.d, f, indent=1, ensure_ascii=False)

    def write(self, name, text):
        os.makedirs(self.out, exist_ok=True)
        p = os.path.join(self.out, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        return p


def sort(r, st, rules):
    """Every rule ends in exactly one place."""
    byid = {x["id"]: x for x in rules["rules"]}
    g = dict(fix=[], question=[], ask=[], unchecked=[], done=[])
    talked = set()

    def add(where, rule, detail, places=(), more=0):
        x = byid[rule]
        g[where].append(dict(rule=rule, title=x["title" if where in ("fix", "question") else "topic"], guideline=x["guideline"], detail=detail, where=list(places), more=more, fix=x["fix"], why=x["why"]))
    for h in r["found"]:
        talked.add(h["rule"])
        h["more"] = max(0, len(h["where"]) - 4); h["where"] = h["where"][:4]
        n = st.d["notes"].get(h["rule"] + "/" + h["level"]) or st.d["notes"].get(h["rule"])
        if n and n["what"] in ("wrong", "leave") and h["detail"] in n.get("about", []):
            add("done", h["rule"], ("Not a problem: " if n["what"] == "wrong" else "You chose to leave it: ") + n["text"])
        else:
            add(h["level"], h["rule"], h["detail"], h["where"], h["more"])
    for rule, n in ((x["rule"], x) for x in st.d["places"]):
        add("done", rule, "%s: %s (%s)" % ("Not a problem" if n["what"] == "wrong" else "You chose to leave it", n["text"], n["file"]))
        talked.add(rule)
    for key, n in st.d["notes"].items():
        rule = key.split("/")[0]
        if n["what"] in ("wrong", "leave") or rule not in byid:
            continue
        old = n.get("code") != r["fingerprint"]
        if n["what"] == "ok":
            if rule in talked:
                continue                   # the files still show it: that wins
            talked.add(rule)
            add("unchecked" if old else "done", rule, "Looked at on %s, but the app has changed since." % n["on"] if old else "Looked at it: " + n["text"])
        else:
            talked.add(rule)
            add(n["what"], rule, n["text"] + (" (seen on %s, the app has changed since)" % n["on"] if old else ""))
    for x in rules["rules"]:
        if x["id"] in talked:
            continue
        if x["id"] in r["look_in_the_running_app"]:
            add("unchecked", x["id"], "Needs a look at the running app.")
        elif x["id"] in r["judge_yourself"]:
            add("unchecked", x["id"], "Needs a person's judgement.")
        else:
            add("done", x["id"], r["seen"].get(x["id"], "Nothing found in the files.").capitalize())
    for n in r["notes"]:
        g["unchecked"].append(dict(rule="", title="Part of the app", guideline="", detail=n, where=[], more=0, fix="", why=""))
    for q in rules["ask"]:
        if q["id"] not in r["ask_the_person"]:
            continue
        a = st.d["answers"].get(q["id"])
        item = dict(rule=q["id"], title=q["text"], guideline=q["guideline"], detail="", where=[], more=0, fix="", why="")
        if a == "yes":
            item["detail"] = "You said yes."; g["done"].append(item)
        elif a == "no":
            item["detail"] = "You said no."; item["fix"] = "Sort this out before you submit."; g["fix"].append(item)
        else:
            item["detail"] = "You weren't sure." if a else ""; g["ask"].append(item)
    return g


def count(n, one, many):
    return "%d %s" % (n, one if n == 1 else many)


def headline(g):
    bits = [count(len(g["fix"]), "thing to fix first", "things to fix first")] if g["fix"] else []
    if g["question"]:
        bits.append("%d that Apple could question" % len(g["question"]))
    if g["ask"]:
        bits.append(count(len(g["ask"]), "question for you", "questions for you"))
    if g["unchecked"]:
        bits.append("%d not checked yet" % len(g["unchecked"]))
    return ", ".join(bits) if bits else "Nothing found in %d checks" % len(g["done"])


CSS = """
:root{--bg:#fff;--ink:#111;--ink2:#5b5b60;--line:#e6e6e9;--soft:#f5f5f6;--red:#b3261e;--amber:#8a5300}
@media (prefers-color-scheme:dark){:root{--bg:#000;--ink:#f4f4f5;--ink2:#a3a3aa;--line:#2a2a2d;--soft:#1c1c1e;--red:#ff8a80;--amber:#ffc46b}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
main{max-width:720px;margin:0 auto;padding:56px 24px 72px}h1{font-size:30px;line-height:1.2;margin:0 0 8px;letter-spacing:-.02em}
.lead{margin:0;font-size:18px}.meta{margin:4px 0 0;color:var(--ink2);font-size:14px}
h2{font-size:20px;margin:48px 0 4px;letter-spacing:-.01em}.hint{margin:0 0 8px;color:var(--ink2);font-size:14px}
ol,ul{list-style:none;margin:0;padding:0}li{padding:18px 0;border-top:1px solid var(--line)}li:first-child{border-top:0}
h3{font-size:16px;margin:0;font-weight:600}h3 span{color:var(--ink2);font-weight:400;font-size:14px;display:block}
p.d{margin:4px 0 0}p.w{margin:6px 0 0;color:var(--ink2);font:13px/1.5 ui-monospace,Menlo,Consolas,monospace;overflow-wrap:anywhere}
p.f{margin:10px 0 0;padding:10px 14px;background:var(--soft);border-radius:10px}p.f b{font-weight:600}
.fix h2{color:var(--red)}.question h2{color:var(--amber)}details{margin-top:48px;border-top:1px solid var(--line);padding-top:16px}
summary{cursor:pointer;font-weight:600;padding:10px 0}details li{padding:10px 0}details h3{font-weight:500;font-size:15px}details p.d{color:var(--ink2);font-size:14px}
footer{margin-top:48px;color:var(--ink2);font-size:14px}a{color:inherit}@media print{details{display:none}}
"""


def page(r, g, rules):
    e = lambda s: html.escape(str(s))

    def items(xs, small=False):
        o = []
        for x in xs:
            t = "<h3>%s%s</h3>" % (e(x["title"]), "<span>Apple rule %s</span>" % e(x["guideline"]) if x["guideline"] else "")
            if x["detail"]:
                t += '<p class="d">%s</p>' % e(x["detail"][:1].upper() + x["detail"][1:])
            if x["where"] and not small:
                t += '<p class="w">%s</p>' % "<br>".join(e(w) for w in x["where"] + (["and %d more" % x["more"]] if x["more"] else []))
            if x["fix"] and x["show"]:
                t += '<p class="f"><b>Fix:</b> %s</p>' % e(x["fix"])
            o.append("<li>%s</li>" % t)
        return "<ol>%s</ol>" % "".join(o)
    parts = []
    for k, title, hint in (("fix", "Fix first", "Apple's rule is clear, and this breaks it."), ("question", "Could be questioned", "It depends on the reviewer. Fix it, or be ready to explain it."),
                           ("ask", "Only you can answer", "These can't be seen in the app's files."), ("unchecked", "Not checked", "Nobody has looked at these yet, so they aren't marked as fine.")):
        if g[k]:
            for x in g[k]:
                x["show"] = k in ("fix", "question")
            parts.append('<section class="%s"><h2>%s</h2><p class="hint">%s</p>%s</section>' % (k, title, hint, items(g[k])))
    for x in g["done"]:
        x["show"] = False
    parts.append("<details><summary>Checked, nothing to do (%d)</summary>%s</details>" % (len(g["done"]), items(g["done"], True)))
    return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>App Store check: %s</title><style>%s</style>
<main><h1>App Store check: %s</h1><p class="lead">%s.</p><p class="meta">%s · %s · %s</p>%s
<footer>From <a href="%s">Apple's rules</a> of %s, read on %s. This finds common problems. It can't promise approval: Apple decides.</footer></main></html>
""" % (e(r["app"][0]), CSS, e(r["app"][0]), e(headline(g)), day(), e(r["kind"]), count(r["files"], "file read", "files read"), "".join(parts), PAGE, e(rules["apple_last_updated"]), e(rules["read_on"]))


def day():
    return datetime.date.today().isoformat()


NICE = {"PhotoLibrary": "Photos", "PhotoLibraryAdd": "Saving to Photos", "LocationWhenInUse": "Location", "LocationAlwaysAndWhenInUse": "Location, also in the background", "FaceID": "Face ID", "UserTracking": "Tracking",
        "SpeechRecognition": "Speech recognition", "HealthShare": "Reading Health data", "HealthUpdate": "Writing Health data", "CalendarsFullAccess": "Calendar", "CalendarsWriteOnlyAccess": "Adding to the calendar", "BluetoothAlways": "Bluetooth"}


def review_notes(r, st):
    f, miss = st.d["facts"], []

    def get(k):
        if f.get(k):
            return f[k]
        miss.append(k)
        return "[FILL IN: %s]" % FACTS[k]
    about = get("about")
    o = [about if about.lower().startswith(r["app"][0].lower()) else "%s: %s" % (r["app"][0], about), "", "How to try it:"] + ["%d. %s" % (i, get("test%d" % i)) for i in (1, 2, 3)]
    accounts = "demo-login" in r["ask_the_person"]
    login = f.get("login")
    o += ["", {"none": "No account or login is needed.", "optional": "No login is needed to try the app. A demo account is in the sign-in fields on this page.",
               "needed": "A demo account is in the sign-in fields on this page."}.get(login) or "[FILL IN: login: %s]" % FACTS["login"]]
    if not login:
        miss.append("login")
    if accounts:
        o.append("Deleting the account: " + get("delete"))
    if r["sells"] or f.get("buy"):
        o.append("Purchases: " + get("buy"))
    if r["permissions"]:
        o += ["", "Permissions, and what the app tells people:"] + ["- %s: %s" % (NICE.get(n, n), p["text"] or "[FILL IN: the text is empty in the app]") for p in r["permissions"] for n in [re.sub(r"^NS|UsageDescription$", "", p["name"])]]
    if f.get("new"):
        o += ["", "New in this version: " + f["new"]]
    if f.get("extra"):
        o += ["", f["extra"]]
    warn = []
    if login == "none" and accounts:
        warn.append("The notes say no login is needed, but the app has a sign-up. Check which one is true.")
    text = "\n".join(o) + "\n"
    if len(text.encode("utf-8")) > 4000:
        warn.append("The notes are long. Keep them under 4,000 characters.")
    return text, miss, warn


def numbers(msg):
    n = r"[1-5]\.\d{1,2}(?:\.\d{1,2})?(?:\([a-z]{1,4}\))*"
    out = re.findall(r"guidelines?\s*(?:number\s*)?(%s)" % n, msg, re.I)
    if not out:
        out = [m.group(1) for m in re.finditer(r"(?<![\w.])(%s)(?![\w.]*\d)" % n, msg) if not re.search(r"(version|build|ios|ipados|macos|swift|v)\s*$", msg[max(0, m.start() - 10):m.start()], re.I)]
    return list(dict.fromkeys(x.lower() for x in out))


def under(a, b):
    """5.1.1 covers 5.1.1(v); 2.1 does not cover 2.10."""
    return a == b or (b.startswith(a) and b[len(a)] in "(.")


def rejected(r, st, rules, msg):
    found = numbers(msg)
    if not found:
        print("No rule number in the message. Apple writes it like “Guideline 5.1.1(v)”. Paste the whole message, or read it with the person.")
        return 2
    o = []
    reply = ["Hello,", "", "Thank you for the review.", ""]
    for n in found:
        ms = [x for x in rules["rules"] if any(under(p, n) or under(n, p) for p in x["guideline"].split(" / "))]
        exact = [x for x in ms if n in x["guideline"].split(" / ")]
        ms = exact or ms
        qs = [q for q in rules["ask"] if under(q["guideline"], n)]
        o.append("APPLE RULE %s" % n)
        hit = [h for h in r["found"] if any(h["rule"] == x["id"] for x in ms)]
        more = [x for x in rules["after_rejection"] if under(x["guideline"], n) or under(n, x["guideline"])]
        for x in more:
            o += ["- %s (%s)" % (x["title"], x["guideline"]), "    " + x["why"], "    Fix: " + x["fix"]]
        if not ms and not qs and not more:
            o.append("  Not in our list. Read this part with the person: " + PAGE)
        elif not exact and len(ms) > 1:
            o.append("  This number covers several things. Apple's words in the message say which one.")
        for x in sorted(ms, key=lambda x: not any(h["rule"] == x["id"] for h in hit)):
            o += ["- %s (%s)" % (x["title"], x["guideline"]), "    " + x["why"], "    Fix: " + x["fix"]]
            hs = [h for h in hit if h["rule"] == x["id"]]
            o += ["    In this app: %s%s" % (h["detail"], (" · " + ", ".join(h["where"])) if h["where"] else "") for h in hs] or ["    In this app: nothing found in the files. Look at the screen Apple describes."]
        o += ["- Ask the person: " + q["text"] for q in qs]
        o.append("")
        reply += ["Guideline %s: [FILL IN after the fix: what changed, and where to see it in the app]" % n, ""]
    reply += ["The changes are in build [FILL IN: build number].", "", "Thank you."]
    p = st.write("reply.md", "\n".join(reply) + "\n")
    print("\n".join(o) + "Reply to fill in: " + p)
    return 0


def main(a):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    if len(a) < 2 or a[0] in ("-h", "--help"):
        print(__doc__); return 0 if a[:1] in (["-h"], ["--help"]) else 2
    root, cmd, a = a[0], a[1], a[2:]
    if not os.path.isdir(root):
        stop("No folder at %s. The order is: store_page.py <project folder> %s …" % (root, cmd))
    rules = sc.load(); st = Store(root)
    ids, qs = [x["id"] for x in rules["rules"]], [q["id"] for q in rules["ask"]]
    if cmd not in ("note", "answer", "fact", "page", "rejected"):
        stop("I don't know “%s”. Use note, answer, fact, page or rejected." % cmd)
    if cmd == "answer":
        if len(a) != 2 or a[0] not in qs or a[1] not in ("yes", "no", "unsure"):
            stop("Write: answer <question> yes|no|unsure. Questions: " + ", ".join(qs))
        st.d["answers"][a[0]] = a[1]; st.save(); print("Saved: %s = %s" % tuple(a)); return 0
    if cmd in ("note", "fact") and SECRET.search(" ".join(a)):
        stop("That looks like a password or key, so it was not saved. The person types it in App Store Connect.")
    if cmd == "fact":
        if len(a) != 2 or a[0] not in FACTS or not a[1].strip():
            stop('Write: fact <name> "<text>". Names: ' + ", ".join("%s (%s)" % x for x in FACTS.items()))
        if re.search(r"\w\.(swift|tsx?|jsx?|mm?|json|plist)\b|\w\(\)|\b(empty function|placeholder|not implemented|in (the|this|these) (code|files?))\b|\b(there is no|is not in|isn't in|is missing|does nothing|doesn't work)\b", a[1], re.I):
            stop("Apple reads this text. Write only what the reviewer taps and sees: no file names, no code, no faults. If something is missing, fix it first and leave this fact empty until then.")
        if a[0] == "login" and a[1] not in ("none", "optional", "needed"):
            stop("login is one of: none, optional, needed")
        st.d["facts"][a[0]] = re.sub(r"\s+", " ", a[1]).strip(); st.save(); print("Saved: " + a[0]); return 0
    r = sc.check(root, [(x["rule"], x["file"], x["line"]) for x in st.d["places"]])
    if r is None:
        stop("No Swift, Expo or React Native app found in %s. Give the folder that holds the app's code." % root)
    if cmd == "note":
        at = []
        while "--at" in a and a.index("--at") + 1 < len(a):
            i = a.index("--at"); at.append(a[i + 1]); a = a[:i] + a[i + 2:]
        key = a[0] if a else ""
        rule, _, level = key.partition("/")
        if len(a) != 3 or rule not in ids or level not in ("", "fix", "question") or a[1] not in ("ok", "fix", "question", "wrong", "leave") or not a[2].strip():
            stop('Write: note <rule> ok|fix|question|wrong|leave "<why, or what you saw>". Rules: ' + ", ".join(ids))
        n = dict(what=a[1], text=a[2].strip(), on=day(), code=r["fingerprint"])
        mine = [h["detail"] for h in r["found"] if h["rule"] == rule and level in ("", h["level"])]
        if at:
            seen = {w for h in r["found"] if h["rule"] == rule for w in h["where"]}
            bad = [w for w in at if w not in seen]
            if a[1] not in ("wrong", "leave") or bad:
                stop("Use --at with wrong or leave, and a place printed for %s: %s" % (rule, ", ".join(sorted(seen)) or "none"))
            app = sc.App(root)
            for w in at:
                f, l = w.rsplit(":", 1)
                st.d["places"].append(dict(rule=rule, file=f, line=sc.line(app, (f, int(l))).strip(), what=a[1], text=a[2].strip(), on=day()))
            st.save(); print("Saved: %s = %s at %s" % (rule, a[1], ", ".join(at))); return 0
        if a[1] in ("wrong", "leave"):
            if not mine:
                stop("The checker found nothing for %s, so there is nothing to mark. Seen in the running app and fine? Use: ok" % key)
            n["about"] = mine
        elif a[1] == "ok" and mine:
            stop("The files still show this for %s: %s\nFix it, or use wrong (the checker is mistaken) or leave (the person's choice)." % (rule, "; ".join(mine)))
        st.d["notes"][key] = n; st.save(); print("Saved: %s = %s" % (key, a[1])); return 0
    if cmd == "rejected":
        if a[:1] == ["--file"] and len(a) == 2:
            if not os.path.isfile(a[1]):
                stop("No file at " + a[1])
            msg = open(a[1], encoding="utf-8", errors="replace").read()
        else:
            msg = " ".join(a)
        return rejected(r, st, rules, msg)
    g = sort(r, st, rules)
    p1 = st.write("report.html", page(r, g, rules))
    text, miss, warn = review_notes(r, st)
    p2 = st.write("review-notes.md", text)
    print("%s\nReport: %s\nReview notes: %s" % (headline(g), p1, p2))
    for k, t in (("fix", "Fix first"), ("question", "Could be questioned"), ("ask", "Only the person can answer"), ("unchecked", "Not checked")):
        for x in g[k]:
            print("  %s: %s%s" % (t, x["title"], " [%s]" % x["rule"] if x["rule"] else ""))
    if miss:
        print("Review notes still need: " + ", ".join(dict.fromkeys(miss)))
    for w in warn:
        print("Look at this: " + w)
    return 1 if g["fix"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
