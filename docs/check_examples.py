"""Compare the tables of README.md and docs/ with the source files.

Reads text only: standard library, no import of the skill.
Exit 1 on a difference.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALE = ROOT / "locale"
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL",
           "da-DK", "kab", "hi-IN", "bn-IN", "mwr"]
# mirrors ovos_gui_api_client/enclosure.py
TOPICS = {name: "enclosure." + name.replace("_", ".", 1) for name in (
    "eyes_look", "eyes_blink", "eyes_color", "eyes_spin", "eyes_narrow",
    "eyes_on", "eyes_off", "eyes_reset", "mouth_reset", "mouth_smile",
    "mouth_listen", "mouth_think")}
TOPICS.update(eyes_brightness="enclosure.eyes.level",
              activate_mouth_events="enclosure.mouth.events.activate",
              deactivate_mouth_events="enclosure.mouth.events.deactivate")

source = (ROOT / "__init__.py").read_text(encoding="utf-8")
tree = ast.parse(source)
skill = next(n for n in tree.body
             if isinstance(n, ast.ClassDef) and n.name == "EnclosureControlSkill")
methods = {n.name: n for n in skill.body if isinstance(n, ast.FunctionDef)}
pages = {p: (ROOT / p).read_text(encoding="utf-8") for p in (
    "README.md", "docs/index.md", "docs/voice-commands.md", "docs/bus-messages.md")}
errors = []
compared = 0


def check(ok, what):
    global compared
    compared += 1
    if not ok:
        errors.append(what)


def table(page, first_header):
    """Rows of the table whose first header cell is `first_header`."""
    rows, inside = [], False
    for line in pages[page].splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|"):
            inside = False
        elif cells[0] == first_header:
            inside = True
        elif inside and not cells[0].startswith(":"):
            rows.append(cells)
    check(bool(rows), f"{page}: no table '{first_header}'")
    return rows


def quoted(cell):
    return re.findall(r'"([^"]+)"', cell)


def lines(path):
    return [l.strip() for l in path.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")]


def expand(template, lang, pos=0, stop=""):
    """All sentences of a template; a slot becomes NUL."""
    done, current = [], [""]
    while pos < len(template) and template[pos] not in stop:
        char = template[pos]
        if char in "([":
            options, pos = expand(template, lang, pos + 1, ")" if char == "(" else "]")
            if char == "[":
                options = options + [""]
        elif char == "<":
            end = template.index(">", pos)
            voc = LOCALE / lang / f"{template[pos + 1:end]}.voc"
            options = [s for l in lines(voc) for s in expand(l, lang)[0]]
            pos = end
        elif char == "{":
            pos = template.index("}", pos)
            options = ["\0"]
        elif char == "|":
            done += current
            current = [""]
            pos += 1
            continue
        else:
            options = [char]
        current = [a + b for a in current for b in options]
        pos += 1
    return done + current, pos


def says(intent, lang, sentence):
    wanted = " ".join(sentence.split())
    for template in lines(LOCALE / lang / intent):
        for option in expand(template, lang)[0]:
            pattern = re.escape(" ".join(option.split())).replace("\\\0", "\0")
            if re.fullmatch(pattern.replace("\0", ".+"), wanted):
                return True
    return False


def intent_handlers():
    found = {}
    for method in methods.values():
        for deco in method.decorator_list:
            if isinstance(deco, ast.Call) and deco.func.id == "intent_handler":
                found[deco.args[0].value] = method.name
    return found


def answers(name, seen=None):
    """Patterns for every line a handler can speak."""
    seen = set() if seen is None else seen
    seen.add(name)
    found = []
    for node in ast.walk(methods[name]):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            dialog = LOCALE / "en-US" / f"{node.value}.dialog"
            if re.fullmatch(r"\w+", node.value) and dialog.is_file():
                found += [re.sub(r"\\\{\w+\\\}", ".+", re.escape(l)) for l in lines(dialog)]
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name) and node.func.value.id == "self"):
            if node.func.attr == "speak":
                found.append(re.escape(node.args[0].value))
            elif node.func.attr in methods and node.func.attr not in seen:
                found += answers(node.func.attr, seen)
    return found


def spoken(name, text):
    return any(re.fullmatch(p, text) for p in answers(name))


handlers = intent_handlers()

# commands table
rows = table("docs/voice-commands.md", "Intent")
listed = [r[0].strip("`") for r in rows]
check(sorted(listed) == sorted(p.name for p in (LOCALE / "en-US").glob("*.intent")),
      f"intent rows differ from locale/en-US: {listed}")
check(sorted(listed) == sorted(handlers), "intent rows differ from the handlers")
for intent, say, _, answer in (r for r in rows if r[0].strip("`") in handlers):
    intent = intent.strip("`")
    for text in quoted(say):
        check(says(intent, "en-US", text), f"{intent} does not match '{text}'")
    for text in quoted(answer):
        check(spoken(handlers[intent], text), f"{intent} never says '{text}'")

# README examples
for say, _, answer in table("README.md", "You say"):
    sentence = quoted(say)[0]
    matching = [i for i in handlers if says(i, "en-US", sentence)]
    check(bool(matching), f"README: no intent matches '{sentence}'")
    for text in quoted(answer):
        check(any(spoken(handlers[i], text) for i in matching),
              f"README: '{sentence}' never gives '{text}'")

# brightness rows, with the arithmetic of the source
dumps = {ast.dump(n) for n in ast.walk(skill) if isinstance(n, ast.expr)}
for expr in ("int(float(percent) / float(100) * 30)", "int((i * 100.0) / 30.0)",
             "i < 30", "i < 0 or i > 100",
             "int(float(level) * float(100) / float(30))"):
    check(ast.dump(ast.parse(expr, mode="eval").body) in dumps,
          f"brightness expression is not in the source: {expr}")
percent_words = lines(LOCALE / "en-US" / "percent.voc") + ["%"]
for say, level, answer in table("docs/voice-commands.md", "You say"):
    sentence = quoted(say)[0]
    number = int(re.search(r"\d+", sentence).group())
    if number < 30 and not any(w in sentence for w in percent_words):
        number = int((number * 100.0) / 30.0)
    expected = int(float(number) / float(100) * 30)
    check(says("brightness.intent", "en-US", sentence), f"no match: '{sentence}'")
    check(int(level) == expected, f"'{sentence}': level {level}, source gives {expected}")
    percent = f"{int(float(expected) * float(100) / float(30))}%"
    for text in quoted(answer):
        check(percent in text and spoken("handle_brightness", text),
              f"'{sentence}': answer '{text}', source gives {percent}")

# languages
rows = table("docs/voice-commands.md", "Language")
check([r[0] for r in rows] == LEADERS, "language rows are not the leader list")
for row in rows:
    lang = row[0]
    if row[1] == "not supported":
        check(not (LOCALE / lang).is_dir(), f"{lang} has a locale folder")
        continue
    for intent, cell in zip(("look_left.intent", "spin.intent", "reset.intent"), row[1:]):
        check(says(intent, lang, quoted(cell)[0]), f"{lang} {intent} does not match {cell}")
for text in quoted(next(l for l in pages["README.md"].splitlines()
                        if l.startswith("Sentences in other languages")).replace("(", " (")):
    lang = re.search(re.escape(f'"{text}"') + r" \(([\w-]+)\)", pages["README.md"]).group(1)
    check(says("look_left.intent", lang, text), f"README: {lang} does not match '{text}'")

# settings keys
keys = set(re.findall(r"self\.settings(?:\.get\(|\[)'(\w+)'", source))
listed = {r[0].strip("`") for r in table("README.md", "Key")}
check(keys == listed, f"settings keys: source {sorted(keys)}, README {sorted(listed)}")

# counts, entry point
counts = f"{len(handlers)} intents in {sum(p.is_dir() for p in LOCALE.iterdir())} languages"
check(counts in pages["docs/index.md"], f"index.md does not say '{counts}'")
project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
skill_id = next(iter(project["entry-points"]["ovos.plugin.skill"]))
check(json.loads((LOCALE / "en-US" / "skill.json").read_text())["skill_id"] == skill_id
      and f"skills/{skill_id}/settings.json" in pages["README.md"], "skill id differs")
check(project["name"] in pages["README.md"], "package name is not in the README")

# bus messages
used = {n.attr for n in ast.walk(skill) if isinstance(n, ast.Attribute)
        and isinstance(n.value, ast.Attribute) and n.value.attr == "enclosure"}
rows = table("docs/bus-messages.md", "Method")
check(used == {r[0].strip("`") for r in rows}, f"methods differ, source has {sorted(used)}")
for row in rows:
    method, topic = row[0].strip("`"), row[1].strip("`")
    check(TOPICS.get(method) == topic, f"{method}: topic {topic}")
events = {n.args[0].value for n in ast.walk(skill) if isinstance(n, ast.Call)
          and isinstance(n.func, ast.Attribute) and n.func.attr == "add_event"}
listed = {r[0].strip("`") for r in table("docs/bus-messages.md", "Event")}
check(events == listed, f"events: source {sorted(events)}, page {sorted(listed)}")

# animation timing
frames = [(n.args[0].value, n.args[1].value) for name in ("up_down_animation",
          "left_right_animation") for n in ast.walk(methods[name])
          if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "animate"]
check(frames == [(2, 6), (4, 6), (2, 6), (4, 6)], f"animation times changed: {frames}")
crazy = methods["crazy_eyes_animation"]
choices = next(n.value for n in ast.walk(crazy) if isinstance(n, ast.Assign)
               and getattr(n.targets[0], "id", "") == "choices")
check(len(choices.elts) == 16 and "range(0, 10)" in ast.unparse(crazy)
      and "self.animate(i, 3," in ast.unparse(crazy), "crazy eyes frames changed")

for error in errors:
    print(error)
print(f"compared: {compared}, differences: {len(errors)}")
sys.exit(1 if errors else 0)
