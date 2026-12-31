#!/usr/bin/env python3
"""Check a Mindful Scroll lesson file before pushing it.

    python3 validate.py physics.json
    python3 validate.py physics.json --previous old-physics.json   # also checks no ids were removed

Exits with status 1 if there are errors (the app would reject the file or skip
steps). Warnings are things that load fine but are probably mistakes.
See SCHEMA.md for the format.
"""
import json
import os
import re
import sys

COLORS = {"blue", "green", "orange", "purple", "teal", "pink"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".heic", ".gif", ".webp"}
STEP_TYPES = ("read", "choice", "multi", "truefalse", "number", "blank", "free", "video", "task")
TEACHING = ("read", "video", "task")  # no answer to check
LESSON_KINDS = ("lesson", "quiz", "diagnostic", "project")
YOUTUBE_RE = re.compile(r"^https://(www\.|m\.)?(youtube\.com/(watch\?(.*&)?v=|shorts/|embed/|live/)|youtu\.be/)[A-Za-z0-9_-]{11}([?&#/].*)?$")
VIDEO_FILE_RE = re.compile(r"^https://[^\s?#]+\.(mp4|m4v|mov|m3u8)([?#].*)?$", re.I)
BASE_DIR = "."  # folder of the JSON file; image paths are relative to it
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
KHAN_PATH = re.compile(r"^https://www\.khanacademy\.org/(math|science|test-prep|computing|economics-finance-domain|humanities)/[a-z0-9-]+(/[a-z0-9-]+)*$")

errors, warnings = [], []


def err(where, msg):
    errors.append(f"{where}: {msg}")


def warn(where, msg):
    warnings.append(f"{where}: {msg}")


def is_text(v):
    return isinstance(v, str) and v.strip() != ""


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check_image(where, path):
    if not is_text(path):
        return err(where, "image must be a path like \"images/ch3/fig1.png\" or an https link")
    if "://" in path:
        if not path.startswith("https://"):
            err(where, f"image link must start with https:// ({path})")
        return
    if path.startswith("/") or "\\" in path or " " in path:
        err(where, f"image path {path!r}: use forward slashes, no leading /, no spaces")
        return
    ext = os.path.splitext(path)[1].lower()
    if ext not in IMAGE_EXTS:
        err(where, f"image {path!r} must be one of {sorted(IMAGE_EXTS)}")
    full = os.path.join(BASE_DIR, path)
    if not os.path.isfile(full):
        err(where, f"image {path!r} not found next to the JSON file (upload it to the repo too)")
    elif os.path.getsize(full) > 1_500_000:
        warn(where, f"image {path!r} is {os.path.getsize(full) // 1000} KB; keep images under ~1.5 MB (crop or shrink)")


def check_extras(where, s):
    """Fields any step can have: video, code, say, link."""
    if "video" in s:
        v = s["video"]
        if not (isinstance(v, str) and (YOUTUBE_RE.match(v) or VIDEO_FILE_RE.match(v))):
            err(where, "\"video\" must be a YouTube link or an https link ending in .mp4, .m4v, .mov or .m3u8")
        if not is_text(s.get("videoTitle")) and not is_text(s.get("title")):
            warn(where, "video has no \"videoTitle\"")
    if "videoStart" in s and not (isinstance(s["videoStart"], int) and not isinstance(s["videoStart"], bool) and s["videoStart"] >= 0):
        err(where, "\"videoStart\" must be a whole number of seconds")
    for key in ("code", "say", "check", "videoTitle"):
        if key in s and not is_text(s[key]):
            err(where, f"\"{key}\" must be text")
    if is_text(s.get("code")) and max(len(line) for line in s["code"].split("\n")) > 70:
        warn(where, "a code line is over 70 characters; shorter lines are easier to read on a phone")
    if "link" in s:
        check_resources(where, [s["link"]])


def gives_away(s):
    """True if the hint seems to contain the answer."""
    h = (s.get("hint") or "").lower()
    if not h:
        return False
    t = s.get("type")
    if t == "number" and is_num(s.get("value")):
        v = s["value"]
        txt = str(int(v)) if v == int(v) else str(v)
        return re.search(r"(?<![\d.])" + re.escape(txt) + r"(?!\d|\.\d)", h) is not None and len(txt) > 1
    if t == "blank" and s.get("accept"):
        return any(is_text(a) and len(a) > 2 and a.lower() in h for a in s["accept"])
    if t == "choice" and isinstance(s.get("choices"), list) and isinstance(s.get("correct"), int):
        c = s["choices"][s["correct"]] if 0 <= s["correct"] < len(s["choices"]) else ""
        return is_text(c) and len(c) > 4 and c.lower() in h
    return False


def check_step(where, s, quiz=False, scored=False):
    if not isinstance(s, dict):
        return err(where, "step must be an object")
    t = s.get("type")
    check_extras(where, s)
    if "hint" in s:
        if not is_text(s["hint"]):
            err(where, "\"hint\" must be text")
        elif t in TEACHING:
            warn(where, "hints only show on questions, not read steps")
        elif gives_away(s):
            warn(where, "the hint seems to contain the answer; hints should nudge, not tell")
    if "skill" in s and not is_text(s["skill"]):
        err(where, "\"skill\" must be text, e.g. \"Mean Value Theorem\"")
    if scored and t in STEP_TYPES and t not in TEACHING and not is_text(s.get("skill")):
        warn(where, "questions in quizzes and diagnostics need a \"skill\" so the app can track weak spots")
    for key in ("image", "solutionImage"):
        if key in s:
            check_image(f"{where} › {key}", s[key])
    if "image" in s and not is_text(s.get("alt")):
        warn(where, "image has no \"alt\" (a short description of the picture)")
    if t == "read":
        if quiz:
            warn(where, "read step inside a quiz; quizzes are usually questions only")
        if not any(k in s for k in ("image", "video", "code")) and not is_text(s.get("text")):
            err(where, "read step needs \"text\", \"image\", \"video\" or \"code\"")
        elif is_text(s.get("text")) and len(s["text"].split()) > 250:
            warn(where, "read text is very long (over 250 words); it's a phone screen, consider splitting")
        return
    if t == "video":
        if "video" not in s:
            err(where, "video step needs \"video\" (a link)")
        if quiz:
            warn(where, "video step inside a quiz; quizzes are usually questions only")
        return
    if t == "task":
        if not is_text(s.get("title")) and not is_text(s.get("text")):
            err(where, "task needs \"title\" or \"text\"")
        if not is_text(s.get("check")):
            warn(where, "task has no \"check\" (what they should see when it worked)")
        return
    if t not in STEP_TYPES:
        return err(where, f"unknown type {t!r} (use {', '.join(STEP_TYPES)})")
    if not is_text(s.get("prompt")):
        err(where, "needs \"prompt\"")
    if t != "free" and not is_text(s.get("explain")):
        warn(where, "no \"explain\"; it's shown after each answer")
    if t in ("choice", "multi") and "choiceImages" in s:
        ci, c = s["choiceImages"], s.get("choices")
        if not isinstance(ci, list) or not isinstance(c, list) or len(ci) != len(c):
            err(where, "\"choiceImages\" must be a list with one image per choice")
        else:
            for i, img in enumerate(ci):
                check_image(f"{where} › choiceImages[{i}]", img)
    if t == "multi":
        c, a = s.get("choices"), s.get("answers")
        if not (isinstance(c, list) and 2 <= len(c) and all(is_text(x) for x in c)):
            err(where, "\"choices\" must be a list of at least 2 strings")
        elif not (isinstance(a, list) and a and all(isinstance(i, int) and not isinstance(i, bool) and 0 <= i < len(c) for i in a)):
            err(where, f"\"answers\" must be a non-empty list of positions from 0 to {len(c) - 1}")
        elif len(set(a)) != len(a):
            warn(where, "duplicate positions in \"answers\"")
        if "correct" in s:
            warn(where, "multi uses \"answers\" (a list), not \"correct\"; \"correct\" is ignored")
    elif t == "blank":
        a = s.get("accept")
        if not (isinstance(a, list) and a and all(is_text(x) for x in a)):
            err(where, "\"accept\" must be a non-empty list of accepted answers")
        if "___" not in (s.get("prompt") or ""):
            warn(where, "blank prompt has no ___ to show where the blank is")
    elif t == "free":
        if not is_text(s.get("solution")) and "solutionImage" not in s:
            err(where, "free step needs \"solution\" (worked answer) or \"solutionImage\"")
    elif t == "choice":
        c, k = s.get("choices"), s.get("correct")
        if not (isinstance(c, list) and 2 <= len(c) and all(is_text(x) for x in c)):
            err(where, "\"choices\" must be a list of at least 2 strings")
        elif not (isinstance(k, int) and not isinstance(k, bool) and 0 <= k < len(c)):
            err(where, f"\"correct\" must be a position from 0 to {len(c) - 1}")
        elif len(set(c)) != len(c):
            warn(where, "duplicate choices")
        if isinstance(c, list) and len(c) > 5:
            warn(where, "more than 5 choices is hard to read on a phone")
    elif t == "truefalse":
        if not isinstance(s.get("isTrue"), bool):
            err(where, "needs \"isTrue\": true or false")
    elif t == "number":
        if not is_num(s.get("value")):
            err(where, "needs a numeric \"value\"")
        tol = s.get("tolerance")
        if tol is not None and (not is_num(tol) or tol < 0):
            err(where, "\"tolerance\" must be a number ≥ 0")
        v = s.get("value")
        if is_num(v) and v != int(v) and (tol is None or tol < 0.01):
            warn(where, "decimal answer with a tiny tolerance; allow for rounding (e.g. 0.05)")


def check_resources(where, res):
    if not isinstance(res, list):
        return err(where, "\"resources\" must be a list")
    for i, r in enumerate(res):
        w = f"{where} › resources[{i}]"
        if not isinstance(r, dict):
            err(w, "must be an object with \"title\" and \"url\"")
            continue
        if not is_text(r.get("title")):
            err(w, "needs \"title\"")
        url = r.get("url")
        if not (isinstance(url, str) and url.startswith("https://")):
            err(w, "\"url\" must start with https://")
        elif "khanacademy.org" in url and "/search" not in url and not KHAN_PATH.match(url):
            warn(w, f"check this Khan Academy link opens the right page: {url}")


def ids_in(course):
    out = set()
    for card in course.get("fundamentals", []) or []:
        if isinstance(card, dict) and isinstance(card.get("id"), str):
            out.add(card["id"])
    for u in course.get("units", []) or []:
        for l in (u or {}).get("lessons", []) or []:
            if isinstance(l, dict) and isinstance(l.get("id"), str):
                out.add(l["id"])
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    global BASE_DIR
    path = argv[1]
    BASE_DIR = os.path.dirname(os.path.abspath(path))
    try:
        with open(path, encoding="utf-8") as f:
            course = json.load(f)
    except json.JSONDecodeError as e:
        print(f"ERROR {path}: not valid JSON (line {e.lineno}, column {e.colno}): {e.msg}")
        return 1

    if not isinstance(course, dict):
        print("ERROR: top level must be an object")
        return 1
    if course.get("format") != 1:
        err("top", "\"format\" must be 1")
    for key in ("id", "title"):
        if not is_text(course.get(key)):
            err("top", f"needs \"{key}\"")
    if "resources" in course:
        check_resources("top", course["resources"])
    prefix = None if course.get("id") == "physics" else f"{course.get('id')}-"
    units = course.get("units")
    if not isinstance(units, list) or not units:
        err("top", "\"units\" must be a non-empty list")
        units = []

    seen = {}
    lesson_count = 0
    cards = course.get("fundamentals")
    if cards is not None:
        if not isinstance(cards, list):
            err("fundamentals", "must be a list of question cards")
            cards = []
        for ci, card in enumerate(cards):
            cw = f"fundamentals › card {ci + 1}"
            if not isinstance(card, dict):
                err(cw, "must be an object")
                continue
            cid = card.get("id")
            cw = f"fundamentals › {cid or ci + 1}"
            if not (isinstance(cid, str) and ID_RE.match(cid)):
                err(cw, "every card needs an \"id\" (lowercase-with-dashes); its review schedule is saved by id")
            elif prefix and not cid.startswith(prefix):
                err(cw, f"ids in this course must start with {prefix!r}")
            elif cid in seen:
                err(cw, f"id also used by {seen[cid]}")
            else:
                seen[cid] = cw
            if card.get("type") in TEACHING:
                err(cw, "fundamentals must be questions, not read, video or task steps")
            else:
                check_step(cw, card, quiz=True, scored=True)
            if card.get("type") == "free":
                warn(cw, "free-response cards are slow to rep; prefer choice, blank, number or truefalse")
        if len(cards) > 0 and len(cards) < 5:
            warn("fundamentals", "only a few cards; aim for 10+ per course, adding more each unit")
    for ui, u in enumerate(units):
        uw = f"unit {ui + 1}"
        if not isinstance(u, dict):
            err(uw, "must be an object")
            continue
        uid = u.get("id")
        uw = f"unit {uid or ui + 1}"
        if not (isinstance(uid, str) and ID_RE.match(uid)):
            err(uw, "\"id\" must be lowercase-with-dashes")
        elif uid in seen:
            err(uw, f"id also used by {seen[uid]}")
        else:
            seen[uid] = uw
        if not is_text(u.get("title")):
            err(uw, "needs \"title\"")
        if prefix and isinstance(uid, str) and not uid.startswith(prefix):
            err(uw, f"ids in this course must start with {prefix!r} so they never clash with another course")
        if "number" in u and not (isinstance(u["number"], int) and not isinstance(u["number"], bool) and u["number"] > 0):
            err(uw, "\"number\" must be a positive whole number")
        if "resources" in u:
            check_resources(uw, u["resources"])
        if "color" in u and u["color"] not in COLORS:
            warn(uw, f"color {u['color']!r} isn't one of {sorted(COLORS)}; blue will be used")
        lessons = u.get("lessons")
        if not isinstance(lessons, list) or not lessons:
            err(uw, "\"lessons\" must be a non-empty list")
            continue
        for li, l in enumerate(lessons):
            lw = f"{uw} › lesson {li + 1}"
            if not isinstance(l, dict):
                err(lw, "must be an object")
                continue
            lesson_count += 1
            lid = l.get("id")
            lw = f"{uw} › {lid or li + 1}"
            if not (isinstance(lid, str) and ID_RE.match(lid)):
                err(lw, "\"id\" must be lowercase-with-dashes")
            elif prefix and not lid.startswith(prefix):
                err(lw, f"ids in this course must start with {prefix!r}")
            elif lid in seen:
                err(lw, f"id also used by {seen[lid]}")
            else:
                seen[lid] = lw
            if not is_text(l.get("title")):
                err(lw, "needs \"title\"")
            if "xp" in l and not (isinstance(l["xp"], int) and l["xp"] > 0):
                err(lw, "\"xp\" must be a positive whole number")
            kind = l.get("kind", "lesson")
            if kind not in LESSON_KINDS:
                err(lw, f"\"kind\" must be one of {', '.join(LESSON_KINDS)}, not {kind!r}")
            if "pass" in l:
                pw = l["pass"]
                if not (isinstance(pw, int) and not isinstance(pw, bool) and 1 <= pw <= 100):
                    err(lw, "\"pass\" must be a percent from 1 to 100")
                elif kind != "quiz":
                    warn(lw, "\"pass\" only works on a quiz")
            steps = l.get("steps")
            if not isinstance(steps, list) or not steps:
                err(lw, "\"steps\" must be a non-empty list")
                continue
            for si, s in enumerate(steps):
                check_step(f"{lw} › step {si + 1}", s, quiz=(kind in ("quiz", "diagnostic")),
                           scored=(kind in ("quiz", "diagnostic")))
            tasks = [s for s in steps if isinstance(s, dict) and s.get("type") == "task"]
            questions = [s for s in steps if isinstance(s, dict) and s.get("type") not in TEACHING]
            if kind == "project":
                if not tasks:
                    err(lw, "a project needs at least one \"task\" step")
                if questions:
                    warn(lw, "questions are not shown in a project; use read, video and task steps")
                if not is_text(l.get("goal")):
                    warn(lw, "project has no \"goal\" (one sentence: what they will build)")
                if "needs" in l and not (isinstance(l["needs"], list) and all(is_text(n) for n in l["needs"])):
                    err(lw, "\"needs\" must be a list of texts")
                if "minutes" in l and not (isinstance(l["minutes"], int) and not isinstance(l["minutes"], bool) and l["minutes"] > 0):
                    err(lw, "\"minutes\" must be a positive whole number")
                ids = [t.get("id") for t in tasks]
                if any(not (isinstance(i, str) and ID_RE.match(i)) for i in ids):
                    err(lw, "every task needs an \"id\" (lowercase-with-dashes); its tick is saved by id")
                elif len(set(ids)) != len(ids):
                    err(lw, "two tasks in this project have the same \"id\"")
            elif tasks:
                err(lw, "\"task\" steps only show in a lesson with \"kind\": \"project\"")
            elif not questions:
                warn(lw, "no questions")
            if len(steps) > 40:
                warn(lw, f"{len(steps)} steps is very long; consider splitting it into two lessons")
        # A diagnostic should test every skill the unit teaches.
        taught, tested = set(), set()
        for l in lessons:
            if not isinstance(l, dict):
                continue
            k = l.get("kind", "lesson")
            for s in l.get("steps") or []:
                if not isinstance(s, dict) or s.get("type") in TEACHING:
                    continue
                sk = s.get("skill") if is_text(s.get("skill")) else (l.get("title") if k == "lesson" else None)
                if sk:
                    (tested if k == "diagnostic" else taught).add(sk.strip().lower())
        if tested:
            for sk in sorted(taught - tested):
                warn(uw, f"the diagnostic has no question for skill {sk!r}")

    if len(argv) >= 4 and argv[2] == "--previous":
        with open(argv[3], encoding="utf-8") as f:
            old = json.load(f)
        gone = ids_in(old) - ids_in(course)
        for g in sorted(gone):
            err("ids", f"id {g!r} was removed or renamed; saved progress for it will be lost")

    for w in warnings:
        print("warning", w)
    for e in errors:
        print("ERROR  ", e)
    n_cards = len(cards) if isinstance(cards, list) else 0
    print(f"{len(units)} units, {lesson_count} lessons, {n_cards} fundamentals, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
