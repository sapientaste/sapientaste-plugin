#!/usr/bin/env python3
"""store_check.py: looks through an iPhone app's files for things Apple often rejects. It only reads. Nothing leaves the computer.

  python3 store_check.py <project folder>            a plain report
  python3 store_check.py <project folder> --json     the same for an agent to read
  python3 store_check.py --rules [login|paywall|…]   the rules, all or for one kind of screen

SwiftUI, UIKit, Expo and React Native. Any Python 3.8 or newer, no installs, no account, any agent or none.
Exit code: 0 = nothing in "Fix first", 1 = something there, 2 = no app found to read.
It never says an app will be approved: Apple decides, and the rules change.
"""
import argparse, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = {"node_modules", "build", "DerivedData", "Pods", "Carthage", "dist", "vendor", "__pycache__", "coverage", "android", "web-build", "SourcePackages", "fastlane", "docs", "scripts"}
TESTY = re.compile(r"(tests?|uitests|specs?|mocks?|__tests__|__mocks__|previews?|preview content|fixtures|e2e|storybook|stories)$", re.I)
CODE = (".swift", ".m", ".mm", ".ts", ".tsx", ".js", ".jsx")
CONF = (".plist", ".pbxproj", ".xcconfig", ".strings", ".xcstrings", ".storekit", ".entitlements")
CONF_NAMES = {"app.json", "app.config.js", "app.config.ts", "package.json", "project.yml", "project.yaml", "Podfile", "Package.swift"}
MAX = 1_500_000


def clean(src, swift):
    """Takes out comments, keeps every line where it was. Strings stay (a // inside a web address is not a comment)."""
    out, i, n = [], 0, len(src)
    while i < n:
        c, two = src[i], src[i:i + 2]
        if two == "//":
            j = src.find("\n", i)
            i = n if j < 0 else j
        elif two == "/*":
            depth, j = 1, i + 2
            while j < n and depth:
                if src[j:j + 2] == "*/":
                    depth -= 1; j += 2
                elif swift and src[j:j + 2] == "/*":
                    depth += 1; j += 2
                else:
                    j += 1
            out.append("\n" * src.count("\n", i, j)); i = j
        elif src[i:i + 3] == '"""' or (c == "`" and not swift):
            q = '"""' if c == '"' else "`"
            j = src.find(q, i + len(q))
            j = n if j < 0 else j + len(q)
            out.append(src[i:j]); i = j
        elif c == '"' or (c == "'" and not swift):
            j = i + 1
            while j < n and src[j] not in (c, "\n"):
                j += 2 if src[j] == "\\" else 1
            j = min(j, n)
            if j < n and src[j] == c:
                out.append(src[i:j + 1]); i = j + 1
            else:
                out.append(c); i += 1      # an apostrophe in plain text, not a string
        else:
            out.append(c); i += 1
    return "".join(out)


def block_end(s, i):
    """i = position of a {. Returns the position after its closing }."""
    d, j, n = 0, i, len(s)
    while j < n:
        if s[j] == '"':
            j += 1
            while j < n and s[j] not in '"\n':
                j += 2 if s[j] == "\\" else 1
        elif s[j] == "{":
            d += 1
        elif s[j] == "}":
            d -= 1
            if d == 0:
                return j + 1
        j += 1
    return n


def blank(s, a, b):
    return s[:a] + "\n" * s.count("\n", a, b) + s[b:]


def only_release(s):
    """Swift: takes out previews and code that only runs while developing."""
    for m in reversed(list(re.finditer(r"#Preview\b[^{\n]*\{|struct\s+\w+\s*:\s*PreviewProvider\s*\{", s))):
        s = blank(s, m.start(), block_end(s, m.end() - 1))
    lines, stack = s.split("\n"), []
    for k, l in enumerate(lines):
        t = l.strip()
        if t.startswith("#if"):
            stack.append("off" if re.match(r"#if\s+(DEBUG|targetEnvironment\(simulator\)|os\((macOS|watchOS|tvOS)\))\s*$", t) else "other" if re.match(r"#if\s+!\s*DEBUG\s*$", t) is None else "release")
            lines[k] = ""
        elif t.startswith(("#else", "#elseif")) and stack:
            stack[-1] = {"off": "on", "release": "off"}.get(stack[-1], stack[-1]); lines[k] = ""
        elif t.startswith("#endif") and stack:
            stack.pop(); lines[k] = ""
        elif "off" in stack:
            lines[k] = ""
    return "\n".join(lines)


class App:
    def __init__(self, root):
        self.root, self.code, self.conf, self.skipped = root, {}, {}, []
        self.read(root)
        self.settings = self.project_here(root)
        up = os.path.abspath(root)
        for _ in range(2):                 # given an inner folder: the project's settings live above it
            if self.settings:
                break
            up = os.path.dirname(up)
            if up in (os.path.expanduser("~"), os.path.dirname(up)):
                break
            if self.project_here(up):
                self.settings = True
                for f in sorted(os.listdir(up)):
                    for p in ([os.path.join(up, f, "project.pbxproj")] if f.endswith(".xcodeproj") else [os.path.join(up, f)] if f in CONF_NAMES or f.endswith((".plist", ".storekit")) else []):
                        if os.path.isfile(p) and os.path.getsize(p) <= 20 * MAX:
                            self.conf["../" + os.path.relpath(p, up).replace(os.sep, "/")] = open(p, encoding="utf-8", errors="replace").read()
        self.sum_up()

    @staticmethod
    def project_here(d):
        try:
            return any(f.endswith(".xcodeproj") or f in ("app.json", "app.config.js", "app.config.ts", "project.yml", "project.yaml") for f in os.listdir(d))
        except OSError:
            return False

    def read(self, root):
        for d, dirs, files in os.walk(root):
            dirs[:] = sorted(x for x in dirs if x not in SKIP and not x.startswith(".") and not TESTY.search(x)
                             and not x.endswith((".xcassets", ".app", ".framework", ".xcframework", ".xcarchive", ".xcresult", ".bundle")))
            for f in sorted(files):
                p, ext = os.path.join(d, f), os.path.splitext(f)[1].lower()
                rel = os.path.relpath(p, root).replace(os.sep, "/")
                stem = os.path.splitext(f)[0]
                is_conf = ext in CONF or f in CONF_NAMES
                if not (ext in CODE or is_conf) or f.endswith((".min.js", ".d.ts")) or re.search(r"(Tests?|\.test|\.spec|\.stories)$", stem) or re.match(r"(babel|metro|jest|eslint|tailwind|webpack)\.", f):
                    continue
                try:
                    if os.path.getsize(p) > (20 * MAX if f == "project.pbxproj" else MAX):
                        self.skipped.append(rel); continue
                    raw = open(p, encoding="utf-8", errors="replace").read()
                except OSError:
                    self.skipped.append(rel); continue
                if is_conf:
                    self.conf[rel] = raw
                else:
                    sw = ext == ".swift"
                    t = clean(raw, sw)
                    self.code[rel] = only_release(t) if sw else t

    def sum_up(self):
        pk = "\n".join(v for k, v in self.conf.items() if k.endswith("package.json"))
        self.rn = bool(re.search(r'"(react-native|expo)"\s*:', pk))
        self.swift = any(k.endswith((".swift", ".m", ".mm")) for k in self.code)
        self.kind = "Expo / React Native" if self.rn else "Swift" if self.swift else None
        self.allconf = "\n".join(self.conf.values())
        self.strings = [(f, ln, s) for f, t in self.code.items() for ln, s in texts(t, f.endswith(".swift"))]
        self.strings += [(f, ln, s) for f, t in self.conf.items() if f.endswith((".strings", ".xcstrings")) for ln, s in conf_texts(t)]

    def fingerprint(self):
        """Changes when the app's code or settings change, so an old look at the running app isn't trusted for ever."""
        h = hashlib.sha256()
        for part in (self.code, self.conf):
            for k in sorted(part):
                h.update((k + "\0" + part[k] + "\0").encode("utf-8", "replace"))
        return h.hexdigest()[:16]

    def find(self, rx, flags=0):
        r = re.compile(rx, flags)
        return [(f, t.count("\n", 0, m.start()) + 1, m.group(0)) for f, t in self.code.items() for m in r.finditer(t)]

    def has(self, rx, flags=0):
        r = re.compile(rx, flags)
        return any(r.search(t) for t in self.code.values())

    def says(self, rx):
        r = re.compile(rx, re.I)
        return [(f, ln, s) for f, ln, s in self.strings if r.search(s)]


def texts(t, swift):
    out = []
    for m in re.finditer(r'"""(.*?)"""|"((?:[^"\\\n]|\\.)*)"' + ("" if swift else r"|'((?:[^'\\\n]|\\.)*)'|`([^`]*)`|>([^<>{}]*[A-Za-z][^<>{}]*)<"), t, re.S):
        s = next((g for g in m.groups() if g is not None), "")
        if s.strip():
            out.append((t.count("\n", 0, m.start()) + 1, s.strip()))
    return out


def conf_texts(t):
    return [(t.count("\n", 0, m.start()) + 1, m.group(1)) for m in re.finditer(r'"((?:[^"\\\n]|\\.)*)"', t) if m.group(1).strip()]


# what the code uses → the Info.plist keys, any one of which is enough
PERMS = [
    ("the camera", r"AVCaptureDevice\.(requestAccess|authorizationStatus)\(for:\s*\.video|AVCaptureDevice\.default\([^)]*\.video|sourceType\s*[=:]\s*\.camera|launchCameraAsync|requestCameraPermissionsAsync|useCameraPermissions", ["NSCameraUsageDescription"]),
    ("the microphone", r"AVAudioRecorder\(|requestRecordPermission|AVCaptureDevice\.(requestAccess|authorizationStatus)\(for:\s*\.audio|Audio\.requestPermissionsAsync|requestRecordingPermissionsAsync|useAudioRecorder\b", ["NSMicrophoneUsageDescription"]),
    ("speech recognition", r"SFSpeechRecognizer\b|SpeechAnalyzer\b", ["NSSpeechRecognitionUsageDescription"]),
    ("the photo library", r"PHPhotoLibrary\.(requestAuthorization|authorizationStatus)|PHAsset\.fetchAssets|MediaLibrary\.(requestPermissionsAsync|getAssetsAsync)|UIImageWriteToSavedPhotosAlbum|PHAssetChangeRequest|PHAssetCreationRequest|MediaLibrary\.saveToLibraryAsync", ["NSPhotoLibraryUsageDescription", "NSPhotoLibraryAddUsageDescription"]),
    ("location", r"requestWhenInUseAuthorization|requestAlwaysAuthorization|requestForegroundPermissionsAsync|requestBackgroundPermissionsAsync|CLLocationUpdate\.liveUpdates", ["NSLocationWhenInUseUsageDescription", "NSLocationAlwaysAndWhenInUseUsageDescription"]),
    ("contacts", r"CNContactStore\(\)|Contacts\.(requestPermissionsAsync|getContactsAsync)", ["NSContactsUsageDescription"]),
    ("the calendar", r"EKEventStore\(\)|Calendar\.requestCalendarPermissionsAsync", ["NSCalendarsFullAccessUsageDescription", "NSCalendarsWriteOnlyAccessUsageDescription", "NSCalendarsUsageDescription", "NSRemindersFullAccessUsageDescription", "NSRemindersUsageDescription"]),
    ("Health", r"HKHealthStore\(\)", ["NSHealthShareUsageDescription", "NSHealthUpdateUsageDescription"]),
    ("motion", r"CMPedometer\(\)|CMMotionActivityManager\(\)", ["NSMotionUsageDescription"]),
    ("Bluetooth", r"CBCentralManager\(", ["NSBluetoothAlwaysUsageDescription"]),
    ("Face ID", r"deviceOwnerAuthenticationWithBiometrics|LocalAuthentication\.authenticateAsync", ["NSFaceIDUsageDescription"]),
    ("tracking", r"ATTrackingManager\.requestTrackingAuthorization|requestTrackingPermissionsAsync", ["NSUserTrackingUsageDescription"]),
]
USAGE = re.compile(r"(NS\w+UsageDescription)")


def usage_texts(app):
    """Every permission text, from Info.plist, build settings, project.yml or app.json."""
    out = []
    for f, t in app.conf.items():
        if f.endswith(".strings") or f.endswith(".xcstrings"):
            continue
        for m in USAGE.finditer(t):
            rest = t[m.end():m.end() + 600]
            v = re.match(r'\s*</key>\s*<string>(.*?)</string>|\s*</key>\s*<string\s*/>|"?\s*[=:]\s*"((?:[^"\\]|\\.)*)"|"?\s*[=:]\s*\'([^\']*)\'|"?\s*[=:]\s*([^;\n]+)', rest, re.S)
            if v:
                out.append((m.group(1), f, t.count("\n", 0, m.start()) + 1, next((g for g in v.groups() if g is not None), "").strip()))
    return out


def vague(s):
    s = re.sub(r"\$[\(\{][^)}]*[\)\}]|\$PRODUCT_NAME", "App", s).strip()
    if re.match(r"^\$?[A-Z_]+$", s):
        return False                       # a name of another setting: can't be read here
    words = re.findall(r"[^\W\d_]+", s)
    if not words:
        return True
    if not s.isascii():
        return False                       # another language: not ours to judge
    bare = r"(this app|the app|app|we|\w+)\s+(needs?|requires?|wants?|would like|uses?)\s+(to\s+)?(access(\s+to)?|use|permission\s+for)?\s*(your|the)?\s*(\w+\s+)?(camera|microphone|photos?( library)?|location|contacts|calendars?|health data|motion|bluetooth|face id)(\s+access)?\.?$"
    return len(words) < 4 or bool(re.match(bare, s, re.I)) or bool(re.match(r"allow app to (access|use) your [\w ]{3,25}\.?$", s, re.I))


def names(app):
    c, out = app.allconf, []
    for rx in (r"<key>CFBundleDisplayName</key>\s*<string>([^<]+)", r"INFOPLIST_KEY_CFBundleDisplayName\s*=\s*\"?([^\";\n]+)", r"CFBundleDisplayName\"?\s*:\s*\"?([^\"\n,]+)", r"PRODUCT_NAME\s*=\s*\"?([^\";\n]+)"):
        out += re.findall(rx, c)
    for f, t in app.conf.items():
        if f.endswith("app.json"):
            out += re.findall(r'"name"\s*:\s*"([^"]+)"', t)[:1]
    return sorted({n.strip() for n in out if "$" not in n})


def check(root, ignore=()):
    """ignore = places a person or agent has read and settled: (rule, file, the line's own text)."""
    app = App(root)
    if not app.kind:
        return None
    settled = {tuple(i) for i in ignore}
    hits, notes = [], []   # hits: (rule, level, where, detail)
    ok = {}                # rule → why there is nothing to say

    def hit(rule, level, places, detail):
        if places:
            places = [x for x in places if (rule, x[0], line(app, x).strip()) not in settled]
            if not places:
                return
        if callable(detail):
            detail = detail(places)
        same = next((h for h in hits if h["rule"] == rule and h["level"] == level), None)
        if same:
            spots = ["%s:%d" % (f, l) if l else f for f, l, *_ in places]
            same["detail"] += "; " + detail
            same["where"] += spots
            return
        hits.append(dict(rule=rule, level=level, detail=detail, where=["%s:%d" % (f, l) if l else f for f, l, *_ in places]))

    F, Q = "fix", "question"
    # --- unfinished
    ph = app.says(r"\blorem ipsum\b|\bcoming soon\b|\bunder construction\b|\byour text here\b|\bplaceholder (text|image)\b|\bnot (yet )?implemented\b")
    ph = [x for x in ph if "fatalError" not in line(app, x) and not re.search(r"console\.|print\(|throw |Error\(|[lL]og(ger)?\.", line(app, x))]
    if ph:
        hit("placeholder", F, ph, lambda ph: "“%s”" % short(ph[0][2]))
    ex = [x for x in app.says(r"https?://(www\.)?(example\.(com|org)|yourapp|yourdomain|your-?site|placeholder)\b")]
    spare = [x for x in ex if re.search(r"\?\?\s*(URL\(string:\s*)?['\"]https?://", line(app, x))]
    if spare:
        hit("placeholder", Q, spare, lambda spare: "used when the real link is broken: " + short(spare[0][2]))
    ex = [x for x in ex if x not in spare]
    if ex:
        hit("placeholder", F, ex, lambda ex: "a link that goes nowhere: " + short(ex[0][2]))
    dead = dead_buttons(app)
    sample = [d for d in dead if re.search(r"design ?system|gallery|catalog|showcase|playground|styleguide|sampler", d[0].rsplit("/", 1)[-1], re.I)]
    if sample:
        hit("placeholder", Q, sample, "sample buttons in %s: make sure people can't open that page" % sample[0][0].rsplit("/", 1)[-1])
    dead = [d for d in dead if d not in sample]
    if dead:
        hit("placeholder", F, dead, lambda dead: "%d button%s with nothing behind %s: %s" % (len(dead), "s"[:len(dead) > 1], "them" if len(dead) > 1 else "it", ", ".join(sorted({d[2] for d in dead})[:3])))
    hollow = app.find(r"(func|function)\s+((delete|remove|close|erase)\w*Account|report\w*|block(User|Account|Person|Profile)\w*|restore\w*)\s*\([^)]*\)\s*(async\s*)?(throws\s*)?\{\s*\}")
    if hollow:
        hit("placeholder", F, hollow, lambda hollow: "there, but empty, so nothing happens: " + ", ".join(sorted({re.search(r"\s(\w+)\s*\(", h[2]).group(1) for h in hollow})[:4]))
    loc = [x for x in app.says(r"https?://(localhost|127\.0\.0\.1|0\.0\.0\.0|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|[\w.-]+\.ngrok[\w.-]*|staging[.-][\w.-]+|[\w-]+[.-]staging\.[\w.-]+)") if not re.search(r"__DEV__|NODE_ENV|isDebug|DEBUG", line(app, x))]
    if loc:
        hit("test-server", F, loc, lambda loc: short(loc[0][2]))

    # --- accounts
    apple = app.has(r"SignInWithAppleButton|ASAuthorizationAppleIDProvider|expo-apple-authentication|AppleAuthentication\.|provider:\s*['\"]?\.?apple\b|appleAuth\b")
    social = app.find(r"GIDSignIn\b|import GoogleSignIn|FBSDKLoginKit|LoginManager\(\)\.logIn|@react-native-google-signin|expo-auth-session/providers/(google|facebook)|provider:\s*['\"]?\.?(google|facebook|twitter|linked\w+)\b|OAuthProvider\(providerID:\s*\"(google|facebook|twitter)")
    own = app.find(r"\bcreateUser\w*\(|createUserWithEmail|auth\.signUp\(|\bsignUp\w*\(|signInWithOTP|signInWithOtp|registerUser\(|createAccount\w*\(|useSignUp\(")
    made = own + social + (app.find(r"SignInWithAppleButton|ASAuthorizationAppleIDProvider\(|AppleAuthentication\.signInAsync") if apple else [])
    if made:
        gone = app.has(r"delete(My|User|The)?Account|deleteUser\b|removeAccount\b|eraseAccount|closeAccount|account/delete|delete[-_]account|currentUser\?*\.delete\(|user\.delete\(\)") or app.says(r"\bdelete (my |your |the )?account\b|\bclose (my |your )?account\b")
        if gone:
            ok["account-delete"] = "a way to delete the account is there"
        else:
            hit("account-delete", F, made, "people sign in or sign up here, and there is no way to delete the account")
        if social and not apple:
            hit("private-login", Q if own else F, social, "social login with no Sign in with Apple" + (" (you also have your own login, which may be enough)" if own else ""))
    else:
        ok["account-delete"] = ok["private-login"] = "no accounts found"

    # --- privacy link
    said = app.says(r"\bprivacy (policy|notice)\b|^(terms (and|&) )?privacy\b|^\W*privacy\W*$")
    tap = [x for x in said if len(x[2]) <= 32 or "](" in x[2] or tappable(app, x)]
    if said and not tap and not app.says(r"https?://\S*privacy") and not app.has(r"privacy\w*(URL|Url|Link|View|Page|Screen|Sheet)\b") and not re.search(r"https?://\S*privacy", app.allconf):
        hit("privacy-link", Q, said, lambda said: "“%s” is only text: nothing opens when people tap it" % short(said[0][2]))
    elif not (app.says(r"https?://\S*privacy") or tap or app.has(r"privacy(Policy)?(URL|Url|Link)", 0) or re.search(r"https?://\S*privacy", app.allconf)):
        hit("privacy-link", F, [], "none of the files has a link to one")

    # --- permissions
    use = usage_texts(app)
    have = {u[0] for u in use}
    asked, unread = [], []
    for what, rx, keys in PERMS:
        at = app.find(rx)
        if not at:
            continue
        asked.append((what, at))
        if not app.settings and not use:
            unread.append(what)
        elif not have & set(keys):
            if app.rn and re.search(r"expo-(camera|image-picker|av|audio|media-library|location|contacts|calendar|local-authentication|tracking-transparency)", app.allconf):
                hit("permission-text", Q, at, "no text of your own for %s, so people see Expo's general one" % what)
            else:
                hit("permission-text", F, at, "uses %s, but %s is missing" % (what, keys[0]))
    if unread:
        notes.append("The app's settings file wasn't in this folder, so the permission texts for %s weren't checked. Give the folder with the project file." % ", ".join(unread))
    bad = [u for u in use if vague(u[3])]
    if bad:
        hit("permission-text", F if any(not u[3] for u in bad) else Q, [(u[1], u[2]) for u in bad], "%s says “%s”" % (bad[0][0].replace("UsageDescription", "").replace("NS", "", 1), short(bad[0][3]) or "nothing"))
    whole = app.find(r"PHAsset\.fetchAssets|PHPhotoLibrary\.requestAuthorization\(for:\s*\.readWrite|MediaLibrary\.getAssetsAsync")
    if whole:
        hit("too-much-access", Q, whole, "reads the whole photo library")
    allc = app.find(r"enumerateContacts\(|unifiedContacts\(|Contacts\.getContactsAsync")
    if allc:
        hit("too-much-access", Q, allc, "reads all contacts")
    real = [a for a in asked if a[0] not in ("tracking", "Face ID")]
    if real and not app.has(r"openSettingsURLString|openNotificationSettingsURLString|openSettings\(|\.denied\b|['\"]denied['\"]|canAskAgain|\.granted\b|granted\s*[)}?&!]|status\s*!==?\s*['\"]granted"):
        hit("after-no", Q, real[0][1], "asks for %s, and nothing handles a no" % real[0][0])

    # --- AI and tracking
    ai = app.says(r"api\.openai\.com|api\.anthropic\.com|generativelanguage\.googleapis|openrouter\.ai|api\.groq\.com|api\.x\.ai|api\.mistral\.ai|api\.deepseek\.com|api\.replicate\.com|\bfal\.run") 
    ai += app.find(r"import (OpenAI|SwiftOpenAI|AnthropicSwift|GoogleGenerativeAI|FirebaseAI|FirebaseVertexAI)\b|from ['\"](openai|@anthropic-ai/sdk|@google/generative-ai|@ai-sdk/\w+)['\"]")
    if ai:
        yes = app.says(r"(sent|send|shared?|processed|goes)\b.{0,60}\b(OpenAI|ChatGPT|Anthropic|Claude|Google|Gemini|AI (service|provider|company)|third[- ]party)") or app.has(r"ai(Data)?Consent|hasAgreedToAI|aiPermission|consentToAI|acceptedAI", re.I)
        if yes:
            ok["ai-consent"] = "a notice about the AI service is there (check that Not now sends nothing)"
        else:
            hit("ai-consent", Q, ai, "talks to an AI service, and no notice or question about it was found")
    track = app.find(r"import (FBSDKCoreKit|FacebookCore|AppsFlyerLib|AdjustSdk|Adjust|GoogleMobileAds|Singular|BranchSDK|AppLovinSDK|UnityAds)\b|from ['\"](react-native-google-mobile-ads|react-native-fbsdk-next|react-native-appsflyer|react-native-adjust|react-native-branch|react-native-applovin-max)['\"]")
    if track and not app.has(r"ATTrackingManager|requestTrackingPermissionsAsync|react-native-tracking-transparency"):
        hit("tracking", Q, track, "an ad or tracking tool (%s), and Apple's question is never asked" % re.sub(r"import |from |['\"]", "", track[0][2]))

    # --- money
    remote = app.has(r"RevenueCatUI|import SuperwallKit|expo-superwall|react-native-purchases-ui|AdaptyUI")
    buy = app.find(r"\.purchase\(|purchasePackage\(|purchaseProduct\(|purchaseStoreProduct\(|SubscriptionStoreView\(|ProductView\(|StoreView\(|SKPaymentQueue\.default\(\)\.add\(|requestPurchase\(|requestSubscription\(")
    buy = [b for b in buy if re.search(r"import (StoreKit|RevenueCat|Adapty|SuperwallKit)|react-native-(purchases|iap)|expo-iap|Purchases\.", app.code[b[0]]) or b[2].startswith(("Subscr", "SKPay"))]
    kits = "\n".join(t for f, t in app.conf.items() if f.endswith(".storekit"))
    kinds = set(re.findall(r'"type"\s*:\s*"(\w+)"', kits))
    once = bool(kinds) and kinds == {"Consumable"}
    subs = bool(re.search(r'"RecurringSubscription"', kits)) or app.has(r"SubscriptionStoreView|autoRenewable|\.subscription\b|subscriptionPeriod|packageType|\.annual\b|\.monthly\b|requestSubscription")
    if buy and remote:
        notes.append("The paywall comes from an online service, so its price, links and Restore can't be read here. Look at it in the running app.")
    elif buy:
        if not once and not app.has(r"AppStore\.sync\(|restorePurchases|restoreCompletedTransactions|restoreTransactions|getAvailablePurchases"):
            hit("restore", F, buy, "people can buy, but nothing restores a purchase")
        built_in = app.has(r"SubscriptionStoreView\(|ProductView\(|StoreView\(")
        if not built_in and not app.has(r"displayPrice|localizedPrice|priceString|priceLocale|priceFormatStyle|price\.formatted"):
            hit("paywall-price", F, buy, "the price from the store is never shown" + (" (a price is typed in by hand: it will be wrong in other countries)" if app.says(r"[$€£₹]\s?\d") else ""))
        if subs:
            terms = app.says(r"\bterms\b|/eula\b|stdeula") or app.has(r"terms(OfUse|OfService|Of)?(URL|Url|Link)|termsOfService|termsOfUse")
            priv = app.says(r"\bprivacy\b") or app.has(r"privacy(Policy)?(URL|Url|Link)|privacyPolicy")
            miss = [n for n, v in (("Terms", terms), ("Privacy", priv)) if not v]
            if miss:
                hit("paywall-links", F, buy, "no %s link found in the app" % " or ".join(miss))
    sells = app.says(r"\brestore (my |your )?purchases?\b|\bstart (my |your )?(\d+[- ]day )?free trial\b|\btry (it )?free for \d+ days\b")
    store = r"\b(import (StoreKit|RevenueCat\w*|Adapty\w*|SuperwallKit|Qonversion|ApphudSDK|Glassfy|NamiApple|Purchasely|SwiftyStoreKit|Iaphub)|react-native-(purchases|iap|adapty|qonversion)|expo-(iap|superwall|in-app-purchases))"
    if sells and not buy and not remote and not app.has(store) and not re.search(store, app.allconf):
        hit("placeholder", F, sells, lambda sells: "“%s” is offered, but no real store is behind it: nobody can buy" % short(sells[0][2]))
    out = app.find(r"import Stripe\w*|@stripe/stripe-react-native") + app.says(r"(buy|checkout)\.stripe\.com|lemonsqueezy\.com|gumroad\.com/l/|checkout\.paddle\.com|buy\.polar\.sh|checkout\.dodopayments\.com")
    if out:
        hit("outside-payment", Q, out, "a payment outside Apple's: fine for real goods or services, not for things used in the app")
    box = app.says(r"\b(loot ?box|mystery box|gacha|lucky spin|card pack)\b")
    if box and buy and not app.says(r"\b(odds|chance|probability|drop rate)\b"):
        hit("odds", Q, box, lambda box: "“%s” for sale, and no odds found" % short(box[0][2]))

    # --- people posting
    online = app.has(r"Firestore|FirebaseDatabase|supabase|CKContainer|CKDatabase|URLSession|\bfetch\(|axios|convex", re.I)
    post = app.find(r"\b(createPost|publishPost|submitPost|addPost|postComment|addComment|submitComment|createComment|uploadStory|followUser|sendFriendRequest|publicFeed|communityFeed)\w*\(")
    if online and post:
        need = {"report": r"\breport(User|Post|Content|Abuse|Comment|Sheet|View)|reportReason", "block": r"\bblock(User|ed|Account|edUsers)\b|isBlocked", "filter": r"moderat|profan|badWords|objectionable|contentFilter|isAppropriate"}
        said = {"report": r"^report\b", "block": r"^block\b", "filter": r"$^"}
        miss = [k for k in need if not app.has(need[k], re.I) and not app.says(said[k])]
        if miss:
            hit("posting", F if {"report", "block"} & set(miss) else Q, post, "people can post, and no %s was found" % ", ".join(miss))

    # --- words
    rate = app.says(r"\brate (us|this app|our app)\b|\benjoying \w+( \w+)?\?|\b(5|five)[- ]stars?\b|leave (us )?a review")
    if rate and not (app.has(r"requestReview|SKStoreReviewController|StoreReview\.") or app.says(r"write-review|apps\.apple\.com|itunes\.apple\.com") or app.has(r"write-review")):
        hit("own-rating", F, rate, lambda rate: "“%s” without Apple's own pop-up" % short(rate[0][2]))
    oth = [x for x in app.says(r"\b(android|google play|play store|samsung galaxy|windows phone)\b") if " " in x[2] and len(x[2]) < 200 and not re.search(r"Platform\.|android:|https?://|console\.|\bimport\b|\brequire\(", around(app, x)) and not re.search(r"user-?agent|mozilla/", x[2], re.I)]
    if oth:
        hit("other-platforms", Q, oth, lambda oth: "“%s”" % short(oth[0][2]))

    # --- the idea
    nm = names(app)
    crowd = r"\b(flash ?light|torch|wallpapers?|sound ?board|horoscope|tarot|astrology|fortune|palm reader|pomodoro|(egg|focus|kitchen|simple) timer|timer|dating|fart)\b"
    c = [n for n in nm if re.search(crowd, n, re.I)]
    if c:
        hit("crowded", Q, [], "“%s” is a kind Apple calls well established. What does it do that the others don't?" % c[0])
    web = [w for w in app.find(r"WKWebView\(|react-native-webview") if not re.search(r"loadFileURL|loadHTMLString|SchemeHandler|Bundle\.main|require\(|source=\{\{\s*html", app.code[w[0]])]
    screens = len(app.find(r"struct\s+\w+\s*:\s*(some\s+)?View\b")) if app.swift and not app.rn else len([f for f in app.code if f.endswith((".tsx", ".jsx"))])
    if web and screens <= 4:
        hit("too-thin", Q, web, "shows a website, and there are only %d screens or parts of its own" % screens)
    med = app.find(r"import HealthKit|import ResearchKit|import CareKit")
    med += [x for x in app.says(r"\b(diagnos(e|is)|dosage|blood pressure|glucose level|symptom checker|heart rhythm)\b") if len(x[2]) < 120 and not re.search(r"[|\\]", x[2]) and re.search(r"\b(Text|Label|Button|navigationTitle|title)\b|<|>", line(app, x))]
    if med:
        hit("sensitive", Q, med, "health data or health words: Apple looks closer at these")
    kid = [n for n in nm if re.search(r"\b(kids?|children|toddlers?|baby|preschool)\b", n, re.I)]
    if kid:
        hit("sensitive", Q, [], "“%s” sounds made for children: the Kids rules may apply" % kid[0])

    rules = load()
    walk = [r["id"] for r in rules["rules"] if r["how"] == "walk" and (r["id"] != "login-wall" or made) and (r["id"] != "forced-notifications" or app.has(r"UNUserNotificationCenter|expo-notifications"))]
    ask = [a["id"] for a in rules["ask"] if a["when"] == "any" or (a["when"] == "account" and made)]
    byid = {r["id"]: r for r in rules["rules"]}
    hits.sort(key=lambda h: (h["level"] != F, [r["id"] for r in rules["rules"]].index(h["rule"])))
    for h in hits:
        h.update({k: byid[h["rule"]][k] for k in ("guideline", "title", "why", "fix")})
    if app.skipped:
        notes.append("%d file%s too big or not readable, so not checked: %s" % (len(app.skipped), "s"[:len(app.skipped) > 1], ", ".join(app.skipped[:3])))
    return dict(sells=bool(buy or sells), permissions=[dict(name=k, text=t) for k, t in dict((u[0], u[3]) for u in use).items()], fingerprint=app.fingerprint(), app=nm[:1] or [os.path.basename(os.path.abspath(root))], kind=app.kind, files=len(app.code), found=hits, look_in_the_running_app=walk,
                judge_yourself=[j for j in ("crowded", "copycat") if not any(h["rule"] == j for h in hits)], ask_the_person=ask, notes=notes, seen=ok, rules_from=rules["apple_last_updated"], read_on=rules["read_on"])


def dead_buttons(app):
    fine = re.compile(r"\b(cancel|ok|okay|got it|close|dismiss|not now|no|done|keep|never ?mind|later|stay|back|continue editing)\b", re.I)
    out = []
    for f, t in app.code.items():
        if f.endswith(".swift"):
            for m in re.finditer(r'\bButton\(\s*(?:"((?:[^"\\\n]|\\.)*)"([^){}]*)\)|action:\s*)\s*\{\s*\}', t):
                name, rest = m.group(1) or "", m.group(2) or ""
                if "role: .cancel" in rest or fine.search(name):
                    continue
                if not name:
                    lab = re.search(r'"((?:[^"\\\n]|\\.)*)"', t[m.end():m.end() + 160])
                    name = lab.group(1) if lab else "a button"
                    if fine.search(name):
                        continue
                if re.search(r"\.disabled\(true\)", t[m.end():m.end() + 60]):
                    continue
                out.append((f, t.count("\n", 0, m.start()) + 1, short(name)))
        elif f.endswith((".tsx", ".jsx")):
            for m in re.finditer(r"onPress=\{\s*(?:async\s*)?\(\w*\)\s*=>\s*\{\s*\}\s*\}|onPress=\{\s*(noop|undefined|null)\s*\}", t):
                lab = re.search(r">\s*([A-Z][^<>{}\n]{1,40})<|title=\"([^\"]+)\"", t[max(0, m.start() - 80):m.end() + 200])
                name = next((g for g in (lab.groups() if lab else ()) if g), "a button")
                if not fine.search(name):
                    out.append((f, t.count("\n", 0, m.start()) + 1, short(name)))
    return out


def line(app, x):
    t = app.code.get(x[0]) or app.conf.get(x[0], "")
    return t.split("\n")[x[1] - 1] if t and x[1] <= t.count("\n") + 1 else ""


def tappable(app, x):
    """The text itself sits in a link or button: on its line, as the label of a button opened just above, or with a tap right after."""
    ls = app.code.get(x[0], "").split("\n"); i = x[1] - 1
    return bool(re.search(r"Link\(|Button\(|openURL|onPress|href|onTapGesture", ls[i] if i < len(ls) else "")
                or any(re.search(r"(Link|Button|Pressable|Touchable\w+)\b[^}]*[{>]\s*$|label:\s*\{\s*$|onPress=", l) for l in ls[max(0, i - 2):i])
                or any(re.match(r"\s*\.(onTapGesture|underline)", l) for l in ls[i + 1:i + 5]))


def around(app, x):
    ls = app.code.get(x[0], "").split("\n")
    return "\n".join(ls[max(0, x[1] - 3):x[1] + 1])


def short(s, n=60):
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def load():
    return json.load(open(os.path.join(HERE, "app-store-rules.json"), encoding="utf-8"))


def report(r):
    rules = load(); byid = {x["id"]: x for x in rules["rules"]}; asks = {a["id"]: a for a in rules["ask"]}
    o = ["App Store check: %s (%s, %d files read)" % (r["app"][0], r["kind"], r["files"])]

    def part(title, items):
        if items:
            o.extend(["", title])
            for n, h in enumerate(items, 1):
                o.append("%d. %s (Apple rule %s)" % (n, h["title"], h["guideline"]))
                o.append("   Found: " + h["detail"])
                if h["where"]:
                    o.append("   Where: " + ", ".join(h["where"][:8]) + (" and %d more" % (len(h["where"]) - 8) if len(h["where"]) > 8 else ""))
                o.append("   Fix:   " + h["fix"])
    part("FIX FIRST", [h for h in r["found"] if h["level"] == "fix"])
    part("COULD BE QUESTIONED", [h for h in r["found"] if h["level"] != "fix"])
    if not r["found"]:
        o += ["", "Nothing found in the files."]
    look = [byid[i] for i in r["look_in_the_running_app"] + r["judge_yourself"]]
    o += ["", "NOT CHECKED HERE: look at the running app"] + ["- %s (%s)" % (x["title"], x["guideline"]) for x in look] + ["- " + n for n in r["notes"]]
    o += ["", "ONLY YOU CAN ANSWER"] + ["- " + asks[i]["text"] for i in r["ask_the_person"]]
    o += ["", "From Apple's rules of %s. This finds common problems. It can't promise approval: Apple decides." % r["rules_from"]]
    return "\n".join(o)


def main():
    a = argparse.ArgumentParser(description="Looks for things Apple often rejects. Only reads files.")
    a.add_argument("folder", nargs="?", default="."); a.add_argument("--json", action="store_true"); a.add_argument("--rules", action="store_true")
    a = a.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    if a.rules:
        k = None if a.folder == "." else a.folder
        for r in load()["rules"]:
            if not k or k in r["when"]:
                print("%s (%s)\n  %s\n  Fix: %s" % (r["title"], r["guideline"], r["why"], r["fix"]))
        return 0
    r = check(a.folder) if os.path.isdir(a.folder) else None
    if r is None:
        print(json.dumps(dict(error="no iPhone app found")) if a.json else "No Swift, Expo or React Native app found in %s. Give the folder that holds the app's code." % a.folder)
        return 2
    print(json.dumps(r, indent=1, ensure_ascii=False) if a.json else report(r))
    return 1 if any(h["level"] == "fix" for h in r["found"]) else 0


if __name__ == "__main__":
    sys.exit(main())
