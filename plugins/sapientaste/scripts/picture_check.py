#!/usr/bin/env python3
"""Sapientaste · find icons and emoji standing where a picture belongs, in the app's own code. Reads only, changes nothing.

  python3 picture_check.py <file or folder> [--json]

Finds (SwiftUI, UIKit, Expo / React Native, HTML):
  big icon     an icon set symbol drawn at 34 pt or more that is not a control (play, plus, camera, mic, back … are fine)
  empty state  ContentUnavailableView or an "empty / nothing yet" view whose only picture is a symbol
  emoji        an emoji drawn at 28 pt or more
  same icon    one symbol at the start of 4 or more different rows or cards in one file
Each line: file:line · what · what to do. Exit 0 = none, 1 = found, 2 = nothing to read.
What to do is always the same: find_pictures for that screen says what belongs there; a made picture comes from ChatGPT or
Higgsfield (ask once), code only for 3D and simple shapes. An app that already exists: tell the person, change it on their yes.
"""
import json, os, re, sys

SKIP = {".git", "node_modules", "Pods", "build", "DerivedData", ".build", ".expo", "dist", ".next", ".sapientaste", ".agents", ".claude"}
EXT = (".swift", ".m", ".tsx", ".jsx", ".ts", ".js", ".html", ".vue")
CONTROL = re.compile(r"\b(play|pause|stop|record|plus|add|minus|remove|xmark|close|x|camera|shutter|mic|microphone|arrow|chevron|back|next|forward|backward|left|right|up|down|menu|search|magnifyingglass|send|paperplane|phone|call|ellipsis|more|delete|power|shuffle|repeat|skip|goforward|gobackward|heart|share|qrcode|scan|faceid|touchid|flash|bolt\.slash|speaker|applelogo|google|apple|logo)\b", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
EMPTY = re.compile(r"\b(no [\w ]{2,24} yet|nothing (here|yet|to)|empty|no results|get started by|add your first)\b", re.I)


def words(name):
    return re.sub(r"[._-]", " ", re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name))


def is_control(name):
    return bool(CONTROL.search(words(name)))


def size_after(lines, i, inline=True):
    """The biggest size set on this view: its own line and the modifier lines (.font, .frame, .imageScale) right under it."""
    best, k = 0, i
    while k < len(lines) and k < i + 8:
        t = lines[k]
        if k > i and not re.match(r"\s*[.)]", t):
            break
        for m in re.finditer(r"\.font\(\s*\.system\(\s*size:\s*(\d+)", t): best = max(best, int(m.group(1)))
        if ".resizable()" in "".join(lines[i:k + 1]):
            for m in re.finditer(r"\.frame\([^)]*?(?:width|height|maxWidth|maxHeight):\s*(\d+)", t): best = max(best, int(m.group(1)))
        if re.search(r"\.font\(\s*\.largeTitle", t): best = max(best, 34)
        k += 1
    return best


def scan(path, text):
    out, lines, first = [], text.split("\n"), {}
    def hit(n, kind, what, fix): out.append(dict(file=path, line=n + 1, kind=kind, what=what, fix=fix))
    PIC = "call find_pictures for this screen and put its picture here (made with ChatGPT or Higgsfield: ask once; code only for 3D and simple shapes)"
    for i, t in enumerate(lines):
        if re.match(r"\s*(//|\*|/\*)", t): continue
        near = "\n".join(lines[max(0, i - 6):i + 9])
        for m in re.finditer(r"ContentUnavailableView\b[^\n]*(?:\n[^\n]*){0,3}?systemImage:\s*\"([^\"]+)\"", "\n".join(lines[i:i + 4])):
            if t.count("ContentUnavailableView"):
                hit(i, "empty state", f'an empty screen whose only picture is the symbol "{m.group(1)}"', PIC)
            break
        for m in re.finditer(r"Image\(systemName:\s*\"([^\"]+)\"", t):
            name, sz = m.group(1), size_after(lines, i)
            if sz >= 34 and not is_control(name):
                hit(i, "empty state" if EMPTY.search(near) else "big icon", f'the symbol "{name}" at {sz} pt', PIC)
            elif sz < 34 and not is_control(name): first.setdefault(name, []).append(i)
        for m in re.finditer(r"<(?:Ionicons|Feather|MaterialIcons|MaterialCommunityIcons|FontAwesome\w*|AntDesign|Entypo|Octicons|SymbolView|HugeiconsIcon|Icon)\b([^>]*)", "\n".join(lines[i:i + 6]) if re.search(r"<(Ionicons|Feather|Material|FontAwesome|AntDesign|Entypo|Octicons|SymbolView|HugeiconsIcon|Icon)", t) else ""):
            a = m.group(1); nm = re.search(r"(?:name|icon)=\{?[\"']?([\w.-]+)", a); sz = re.search(r"size=\{?[\"']?(\d+)", a)
            name = nm.group(1) if nm else "?"
            if sz and int(sz.group(1)) >= 34 and not is_control(name):
                hit(i, "empty state" if EMPTY.search(near) else "big icon", f'the icon "{name}" at {sz.group(1)} pt', PIC)
            break
        lib = re.search(r"from\s+[\"'](lucide-react(?:-native)?|@tabler/icons[\w-]*|phosphor-react(?:-native)?|@phosphor-icons/[\w-]+|@heroicons/[\w/-]+)[\"']", text) if "<" in t else None
        if lib:
            names = set(re.findall(r"\b([A-Z]\w+)\b", " ".join(re.findall(r"import\s*\{([^}]*)\}\s*from\s*[\"'](?:lucide|@tabler|phosphor|@phosphor|@heroicons)", text))))
            for m in re.finditer(r"<([A-Z]\w+)\b[^>]*?size=\{?[\"']?(\d+)", t):
                if m.group(1) in names and int(m.group(2)) >= 34 and not is_control(m.group(1)):
                    hit(i, "empty state" if EMPTY.search(near) else "big icon", f'the icon "{m.group(1)}" at {m.group(2)} pt', PIC)
        for m in re.finditer(r"Text\(\s*\"([^\"]{1,6})\"\s*\)", t):
            if EMOJI.search(m.group(1)) and size_after(lines, i) >= 28: hit(i, "emoji", f"the emoji {m.group(1)} at {size_after(lines, i)} pt", PIC)
        if path.endswith((".tsx", ".jsx", ".js", ".html", ".vue")):
            m = re.search(r"font-?[sS]ize[\"']?\s*:\s*[\"']?(\d+)[^>]*>\s*([^<\s]{1,4})\s*<", t)
            if m and EMOJI.search(m.group(2)) and int(m.group(1)) >= 28: hit(i, "emoji", f"the emoji {m.group(2)} at {m.group(1)} pt", PIC)
    for name, at in first.items():
        if len(at) >= 4 and name not in ("circle", "circle.fill", "checkmark", "checkmark.circle.fill", "info.circle", "star.fill", "star"):
            hit(at[0], "same icon", f'the symbol "{name}" is used {len(at)} times', "when these are rows or cards, show the thing itself (photo, cut-out, face, its own drawing) or drop the icon")
    return out


def main(argv):
    where = [a for a in argv if not a.startswith("--")]
    if not where: print(__doc__); return 2
    files = []
    for w in where:
        if os.path.isfile(w): files.append(w)
        for d, ds, fs in os.walk(w):
            ds[:] = [x for x in ds if x not in SKIP and not x.startswith(".")]
            files += [os.path.join(d, f) for f in fs if f.endswith(EXT) and not f.endswith((".min.js", ".d.ts")) and not re.search(r"\.(test|spec)\.", f)]
    found, seen = [], 0
    for f in sorted(files)[:3000]:
        try:
            if os.path.getsize(f) > 800_000: continue
            text = open(f, encoding="utf-8", errors="ignore").read()
        except OSError: continue
        seen += 1; found += scan(f, text)
    if "--json" in argv: print(json.dumps(dict(files=seen, found=found), ensure_ascii=False)); return 1 if found else (0 if seen else 2)
    if not seen: print("No app code found here."); return 2
    for x in found: print(f"{x['file']}:{x['line']} · {x['kind']} · {x['what']} → {x['fix']}")
    print(f"{len(found)} place(s) where an icon or emoji stands in for a picture · {seen} file(s) read" if found else f"No icon stands in for a picture · {seen} file(s) read")
    return 1 if found else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
