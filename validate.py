#!/usr/bin/env python3
"""Validate a datapack's mcfunction files against a Minecraft command tree
(misode/mcmeta commands/data.json). Usage: validate.py <pack_dir> <tree.json> [registries.json] [--legacy-text]

--legacy-text : text components must be JSON with camelCase clickEvent/hoverEvent (pre-1.21.5)
"""
import json, os, re, sys

# ------------------------------------------------------------------ SNBT
class SnbtError(Exception):
    pass


class R:
    def __init__(self, s, i=0):
        self.s, self.i = s, i

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in " \t\n":
            self.i += 1

    def expect(self, c):
        self.ws()
        if self.peek() != c:
            raise SnbtError(f"expected '{c}' at {self.i}: ...{self.s[self.i:self.i+30]!r}")
        self.i += 1


UNQ = re.compile(r"[A-Za-z0-9_\-.+]+")
NUM = re.compile(r"^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?[bBsSlLfFdD]?$|^[-+]?\d+[uU]?[bBsSiIlL]$|^0x[0-9a-fA-F]+$")


def snbt_value(r):
    r.ws()
    c = r.peek()
    if c == "{":
        r.i += 1
        out = {}
        r.ws()
        if r.peek() == "}":
            r.i += 1
            return out
        while True:
            r.ws()
            if r.peek() in "\"'":
                k = snbt_quoted(r)
            else:
                m = UNQ.match(r.s, r.i)
                if not m:
                    raise SnbtError(f"bad key at {r.i}: {r.s[r.i:r.i+20]!r}")
                k = m.group(0)
                r.i = m.end()
            r.expect(":")
            out[k] = snbt_value(r)
            r.ws()
            if r.peek() == ",":
                r.i += 1
                continue
            r.expect("}")
            return out
    if c == "[":
        r.i += 1
        r.ws()
        if re.match(r"[BIL];", r.s[r.i:r.i+2]):
            r.i += 2
        out = []
        r.ws()
        if r.peek() == "]":
            r.i += 1
            return out
        while True:
            out.append(snbt_value(r))
            r.ws()
            if r.peek() == ",":
                r.i += 1
                continue
            r.expect("]")
            return out
    if c in "\"'":
        return snbt_quoted(r)
    m = UNQ.match(r.s, r.i)
    if not m:
        raise SnbtError(f"bad value at {r.i}: {r.s[r.i:r.i+20]!r}")
    r.i = m.end()
    t = m.group(0)
    if t in ("true", "false"):
        return t == "true"
    if NUM.match(t):
        return float(re.sub(r"[bBsSlLfFdDiIuU]+$", "", t)) if any(ch in t for ch in ".eE") else int(re.sub(r"[bBsSlLfFdDiIuU]+$", "", t), 0)
    return t  # unquoted string


def snbt_quoted(r):
    q = r.peek()
    r.i += 1
    out = []
    while True:
        if r.i >= len(r.s):
            raise SnbtError("unterminated string")
        c = r.s[r.i]
        if c == "\\":
            out.append(r.s[r.i + 1])
            r.i += 2
            continue
        if c == q:
            r.i += 1
            return "".join(out)
        out.append(c)
        r.i += 1


def parse_snbt_at(s, i):
    r = R(s, i)
    v = snbt_value(r)
    return v, r.i


# ------------------------------------------------------------------ text component checks
TEXT_KEYS = {"text", "type", "color", "bold", "italic", "underlined", "strikethrough", "obfuscated", "font",
             "insertion", "shadow_color", "extra", "translate", "with", "fallback", "score", "selector", "separator",
             "keybind", "nbt", "storage", "entity", "block", "interpret", "source", "object", "sprite", "atlas", "player", "hat"}
NEW_CLICK = {"open_url": {"url"}, "run_command": {"command"}, "suggest_command": {"command"},
             "change_page": {"page"}, "copy_to_clipboard": {"value"}, "show_dialog": {"dialog"}, "custom": {"id", "payload"}}
OLD_CLICK = {"open_url": {"value"}, "run_command": {"value"}, "suggest_command": {"value"},
             "change_page": {"value"}, "copy_to_clipboard": {"value"}}


def click_commands(v):
    out = []
    if isinstance(v, list):
        for x in v:
            out += click_commands(x)
    elif isinstance(v, dict):
        for k in ("click_event", "clickEvent"):
            c = v.get(k)
            if isinstance(c, dict) and c.get("action") == "run_command":
                out.append(c.get("command", c.get("value", "")))
        for k in ("extra", "with"):
            if k in v:
                out += click_commands(v[k])
    return out


def check_text(v, legacy, where):
    errs = []
    if isinstance(v, str):
        return errs
    if isinstance(v, list):
        for x in v:
            errs += check_text(x, legacy, where)
        return errs
    if not isinstance(v, dict):
        return [f"{where}: text component is {type(v).__name__}"]
    for k, x in v.items():
        if legacy:
            if k == "clickEvent":
                a = x.get("action")
                if a not in OLD_CLICK or set(x) - {"action"} != OLD_CLICK[a]:
                    errs.append(f"{where}: bad legacy clickEvent {x}")
                continue
            if k == "hoverEvent":
                if x.get("action") != "show_text" or "contents" not in x:
                    errs.append(f"{where}: legacy hoverEvent needs contents: {x}")
                else:
                    errs += check_text(x["contents"], legacy, where)
                continue
            if k in ("click_event", "hover_event"):
                errs.append(f"{where}: {k} does not exist before 1.21.5")
                continue
        else:
            if k == "click_event":
                a = x.get("action")
                if a not in NEW_CLICK or set(x) - {"action"} != NEW_CLICK[a]:
                    errs.append(f"{where}: bad click_event {x}")
                continue
            if k == "hover_event":
                if x.get("action") != "show_text" or set(x) != {"action", "value"}:
                    errs.append(f"{where}: bad hover_event {x}")
                else:
                    errs += check_text(x["value"], legacy, where)
                continue
            if k in ("clickEvent", "hoverEvent"):
                errs.append(f"{where}: {k} was renamed in 1.21.5")
                continue
        if k not in TEXT_KEYS:
            errs.append(f"{where}: unknown text key {k!r}")
        if k in ("extra", "with"):
            errs += check_text(x, legacy, where)
        if k == "score" and not (isinstance(x, dict) and {"name", "objective"} <= set(x)):
            errs.append(f"{where}: bad score component {x}")
    return errs


# ------------------------------------------------------------------ command parsing
SEL_KEYS = {"x", "y", "z", "dx", "dy", "dz", "distance", "scores", "tag", "team", "limit", "sort", "level", "gamemode",
            "name", "x_rotation", "y_rotation", "type", "nbt", "advancements", "predicate"}


class Fail(Exception):
    pass


def read_until_space_balanced(s, i):
    depth = 0
    q = None
    j = i
    while j < len(s):
        c = s[j]
        if q:
            if c == "\\":
                j += 2
                continue
            if c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c in "[{(":
            depth += 1
        elif c in "]})":
            depth -= 1
        elif c == " " and depth == 0:
            break
        j += 1
    return s[i:j], j


RL = re.compile(r"#?([a-z0-9_.\-]+:)?[a-z0-9_.\-/]+")


class Ctx:
    def __init__(self, legacy, regs, functions, ctx_errors):
        self.legacy, self.regs, self.functions, self.errs = legacy, regs, functions, ctx_errors


def parse_arg(parser, props, s, i, ctx):
    """Return end index or raise Fail."""
    tok, j = read_until_space_balanced(s, i)
    if tok == "":
        raise Fail("empty")
    if parser == "brigadier:bool":
        if tok not in ("true", "false"):
            raise Fail("bool")
        return j
    if parser in ("brigadier:integer", "brigadier:float", "brigadier:double", "brigadier:long"):
        pat = r"-?\d+" if parser in ("brigadier:integer", "brigadier:long") else r"-?(\d+\.?\d*|\.\d+)"
        if not re.fullmatch(pat, tok):
            raise Fail("number")
        val = float(tok)
        if props:
            if "min" in props and val < props["min"]:
                raise Fail(f"{tok} < min {props['min']}")
            if "max" in props and val > props["max"]:
                raise Fail(f"{tok} > max {props['max']}")
        return j
    if parser == "brigadier:string":
        t = props.get("type")
        if t == "greedy":
            return len(s)
        if t == "word":
            m = re.match(r"[A-Za-z0-9_\-.+]+", s[i:])
            if not m:
                raise Fail("word")
            return i + m.end()
        if s[i] in "\"'":
            r = R(s, i)
            snbt_quoted(r)
            return r.i
        m = re.match(r"[A-Za-z0-9_\-.+]+", s[i:])
        if not m:
            raise Fail("phrase")
        return i + m.end()
    if parser in ("minecraft:entity", "minecraft:score_holder", "minecraft:game_profile"):
        if tok.startswith("@"):
            m = re.match(r"@[parsen]", tok)
            if not m:
                raise Fail("selector")
            rest = tok[2:]
            if rest:
                if not (rest.startswith("[") and rest.endswith("]")):
                    raise Fail("selector args")
                for part in split_top(rest[1:-1]):
                    if "=" not in part:
                        raise Fail("selector arg")
                    k, v = part.split("=", 1)
                    if k.strip() not in SEL_KEYS:
                        raise Fail(f"unknown selector key {k}")
                    if k.strip() == "scores" and not re.fullmatch(r"\{([A-Za-z0-9_.+\-]+=(-?\d+)?(\.\.)?(-?\d+)?,?)*\}", v.replace(" ", "")):
                        raise Fail(f"bad scores {v}")
                    if k.strip() == "type" and not RL.fullmatch(v.lstrip("!")):
                        raise Fail("bad type")
                    if k.strip() == "gamemode" and v.lstrip("!") not in ("survival", "creative", "adventure", "spectator"):
                        raise Fail("bad gamemode")
            if props.get("amount") == "single" and tok[1] in "ae" and "limit=1" not in tok:
                raise Fail("selector may match several")
            if props.get("type") == "players" and tok[1] == "e" and "type=minecraft:player" not in tok and "type=player" not in tok:
                raise Fail("players only")
            return j
        if parser == "minecraft:score_holder" and tok in ("*",):
            return j
        if re.fullmatch(r"[#A-Za-z0-9_.\-+]+", tok):
            return j
        raise Fail("entity")
    if parser == "minecraft:objective":
        if not re.fullmatch(r"[A-Za-z0-9_.\-+]+", tok):
            raise Fail("objective")
        return j
    if parser == "minecraft:objective_criteria":
        return j
    if parser in ("minecraft:resource_location", "minecraft:dimension", "minecraft:function", "minecraft:resource",
                  "minecraft:resource_key", "minecraft:resource_or_tag", "minecraft:resource_or_tag_key",
                  "minecraft:resource_selector", "minecraft:loot_table", "minecraft:loot_predicate", "minecraft:loot_modifier"):
        if not RL.fullmatch(tok):
            raise Fail("resource location")
        reg = props.get("registry") if props else None
        if reg and ctx.regs is not None:
            key = reg.replace("minecraft:", "")
            name = tok.replace("minecraft:", "")
            if key in ctx.regs and ":" not in name and name not in ctx.regs[key]:
                ctx.errs.append(f"unknown {key} id {tok}")
        if parser == "minecraft:function" and not tok.startswith("#") and tok not in ctx.functions:
            ctx.errs.append(f"missing function {tok}")
        return j
    if parser == "minecraft:dialog":
        if s[i] == "{":
            v, e = parse_snbt_at(s, i)
            check_dialog(v, ctx, "inline dialog")
            return e
        if not RL.fullmatch(tok):
            raise Fail("dialog id")
        return j
    if parser == "minecraft:particle":
        m = RL.match(s, i)
        if not m:
            raise Fail("particle")
        name = m.group(0).replace("minecraft:", "")
        if ctx.regs and name not in ctx.regs.get("particle_type", [name]):
            ctx.errs.append(f"unknown particle {name}")
        e = m.end()
        if e < len(s) and s[e] == "{":
            _, e = parse_snbt_at(s, e)
        return e
    if parser in ("minecraft:vec2", "minecraft:column_pos", "minecraft:rotation"):
        return coords(s, i, 2)
    if parser in ("minecraft:vec3", "minecraft:block_pos"):
        return coords(s, i, 3)
    if parser == "minecraft:nbt_path":
        if not re.match(r"[A-Za-z0-9_{\[]", tok):
            raise Fail("nbt path")
        # check any {...} filters parse
        for mm in re.finditer(r"\{", tok):
            try:
                parse_snbt_at(tok, mm.start())
            except SnbtError as e:
                raise Fail(f"nbt path filter: {e}")
        return j
    if parser in ("minecraft:nbt_tag", "minecraft:nbt_compound_tag"):
        try:
            v, e = parse_snbt_at(s, i)
        except SnbtError as e:
            raise Fail(f"snbt: {e}")
        if parser == "minecraft:nbt_compound_tag" and not isinstance(v, dict):
            raise Fail("compound expected")
        return e
    if parser == "minecraft:component":
        if ctx.legacy:
            try:
                dec = json.JSONDecoder()
                v, e = dec.raw_decode(s, i)
            except json.JSONDecodeError as ex:
                raise Fail(f"json component: {ex}")
        else:
            try:
                v, e = parse_snbt_at(s, i)
            except SnbtError as ex:
                raise Fail(f"snbt component: {ex}")
        ctx.errs.extend(check_text(v, ctx.legacy, "component"))
        for cmd in click_commands(v):
            check_command(cmd.lstrip("/"), ctx, "click_event")
        return e
    if parser == "minecraft:int_range":
        if not re.fullmatch(r"-?\d+(\.\.(-?\d+)?)?|\.\.-?\d+", tok):
            raise Fail("int range")
        return j
    if parser == "minecraft:operation":
        if tok not in ("=", "+=", "-=", "*=", "/=", "%=", "<", ">", "><"):
            raise Fail("operation")
        return j
    if parser == "minecraft:gamemode":
        if tok not in ("survival", "creative", "adventure", "spectator"):
            raise Fail("gamemode")
        return j
    if parser == "minecraft:swizzle":
        return j
    if parser == "minecraft:entity_anchor":
        if tok not in ("eyes", "feet"):
            raise Fail("anchor")
        return j
    if parser == "minecraft:time":
        if not re.fullmatch(r"\d+(\.\d+)?[dst]?", tok):
            raise Fail("time")
        return j
    if parser == "minecraft:message":
        return len(s)
    if parser == "minecraft:color":
        return j
    if parser == "minecraft:scoreboard_slot":
        return j
    if parser in ("minecraft:block_predicate", "minecraft:block_state"):
        m = re.match(r"#?([a-z0-9_.\-]+:)?[a-z0-9_.\-/]+", s[i:])
        if not m:
            raise Fail("block")
        name = m.group(0)
        if name.startswith("#"):
            if parser == "minecraft:block_state":
                raise Fail("tag not allowed")
            ns, path = (name[1:].split(":", 1) + [""])[:2] if ":" in name else ("minecraft", name[1:])
            if ns != "minecraft" and ctx.pack and not os.path.exists(os.path.join(ctx.pack, "data", ns, "tags", "block", path + ".json")):
                ctx.errs.append(f"missing block tag {name}")
        elif ctx.regs and name.replace("minecraft:", "") not in ctx.regs.get("block", []):
            ctx.errs.append(f"unknown block {name}")
        e = i + m.end()
        for opener in "[{":
            if e < len(s) and s[e] == opener:
                tok, e = read_until_space_balanced(s, e)
        return e
    if parser == "minecraft:heightmap":
        return j
    raise Fail(f"unsupported parser {parser}")


def split_top(s):
    parts, depth, cur, q = [], 0, "", None
    for c in s:
        if q:
            cur += c
            if c == q:
                q = None
            continue
        if c in "\"'":
            q = c
        if c in "{[":
            depth += 1
        if c in "}]":
            depth -= 1
        if c == "," and depth == 0:
            parts.append(cur)
            cur = ""
            continue
        cur += c
    if cur:
        parts.append(cur)
    return parts


def coords(s, i, n):
    j = i
    for k in range(n):
        tok, e = read_until_space_balanced(s, j)
        if not re.fullmatch(r"[~^]?-?(\d+\.?\d*|\.\d+)?", tok) or tok == "":
            raise Fail("coord")
        j = e
        if k < n - 1:
            if j >= len(s) or s[j] != " ":
                raise Fail("coord count")
            j += 1
    return j


def node_at(tree, path):
    n = tree
    for p in path:
        n = n["children"][p]
    return n


def walk(tree, node, s, i, ctx, depth=0):
    """Try to parse s[i:] from node's children. Returns True if fully consumed at an executable node."""
    if i >= len(s):
        return bool(node.get("executable"))
    if s[i] != " " and depth > 0:
        return False
    if depth > 0:
        i += 1
    if "redirect" in node:
        target = node_at(tree, node["redirect"]) if node["redirect"] else tree
        return walk(tree, target, s, i - 1 if depth > 0 else i, ctx, depth) if False else walk_children(tree, target, s, i, ctx, depth)
    return walk_children(tree, node, s, i, ctx, depth)


def walk_children(tree, node, s, i, ctx, depth):
    children = node.get("children", {})
    if not children and "redirect" in node:
        return walk_children(tree, node_at(tree, node["redirect"]), s, i, ctx, depth)
    # literals first
    for name, ch in children.items():
        if ch["type"] == "literal":
            if s.startswith(name, i) and (i + len(name) == len(s) or s[i + len(name)] == " "):
                if follow(tree, ch, s, i + len(name), ctx, depth):
                    return True
    for name, ch in children.items():
        if ch["type"] == "argument":
            saved = list(ctx.errs)
            try:
                e = parse_arg(ch["parser"], ch.get("properties", {}), s, i, ctx)
            except (Fail, SnbtError):
                ctx.errs[:] = saved
                continue
            if follow(tree, ch, s, e, ctx, depth):
                return True
            ctx.errs[:] = saved
    return False


def follow(tree, ch, s, e, ctx, depth):
    if e >= len(s):
        return bool(ch.get("executable"))
    if s[e] != " ":
        return False
    if "redirect" in ch:
        target = node_at(tree, ch["redirect"])
        return walk_children(tree, target, s, e + 1, ctx, depth + 1)
    if not ch.get("children"):
        # 'execute run' / 'return run' have no children and no redirect: they redirect to the root
        if ch["type"] == "literal" and not ch.get("executable"):
            return walk_children(tree, tree, s, e + 1, ctx, depth + 1)
        return False
    return walk_children(tree, ch, s, e + 1, ctx, depth + 1)


# ------------------------------------------------------------------ dialogs
DIALOG_TYPES = {"notice", "confirmation", "multi_action", "server_links", "dialog_list"}


def check_dialog(d, ctx, where):
    e = ctx.errs
    t = str(d.get("type", "")).replace("minecraft:", "")
    if t not in DIALOG_TYPES:
        e.append(f"{where}: bad dialog type {t}")
    if "title" not in d:
        e.append(f"{where}: dialog needs title")
    allowed = {"type", "title", "external_title", "body", "inputs", "can_close_with_escape", "after_action", "pause",
               "actions", "columns", "exit_action", "yes", "no", "action", "button_width", "dialogs"}
    for k in d:
        if k not in allowed:
            e.append(f"{where}: unknown dialog key {k}")
    if t == "multi_action" and not d.get("actions"):
        e.append(f"{where}: multi_action needs actions")
    body = d.get("body", [])
    for b in body if isinstance(body, list) else [body]:
        if str(b.get("type", "")).replace("minecraft:", "") not in ("plain_message", "item"):
            e.append(f"{where}: bad body type")
    keys = set()
    for inp in d.get("inputs", []):
        it = str(inp.get("type", "")).replace("minecraft:", "")
        k = inp.get("key")
        keys.add(k)
        need = {"boolean": {"label"}, "number_range": {"label", "start", "end"}, "single_option": {"label", "options"}, "text": {"label"}}
        if it not in need:
            e.append(f"{where}: bad input type {it}")
            continue
        if not need[it] <= set(inp):
            e.append(f"{where}: input {k} missing {need[it] - set(inp)}")
        if it == "single_option":
            inits = [o for o in inp["options"] if isinstance(o, dict) and o.get("initial") in (True, 1)]
            if len(inits) > 1:
                e.append(f"{where}: several initial options in {k}")
    for b in d.get("actions", []) + [d[x] for x in ("exit_action", "yes", "no", "action") if x in d]:
        if "label" not in b:
            e.append(f"{where}: button without label")
        a = b.get("action")
        if not a:
            continue
        at = str(a.get("type", "")).replace("minecraft:", "")
        if at == "dynamic/run_command":
            used = set(re.findall(r"\$\(([A-Za-z0-9_]+)\)", a.get("template", "")))
            if used - keys:
                e.append(f"{where}: template uses unknown inputs {used - keys}")
            sample = re.sub(r"\$\(([A-Za-z0-9_]+)\)", "1b", a["template"])
            check_command(sample, ctx, where + " template")
        elif at == "run_command":
            check_command(a["command"].lstrip("/"), ctx, where + " button")
        elif at not in ("copy_to_clipboard", "open_url", "suggest_command", "show_dialog", "change_page", "custom", "dynamic/custom"):
            e.append(f"{where}: bad action type {at}")


def check_command(cmd, ctx, where):
    saved = len(ctx.errs)
    ok = walk_children(ctx.tree, ctx.tree, cmd, 0, ctx, 0)
    if not ok:
        ctx.errs.append(f"{where}: does not parse: {cmd[:160]}")


# ------------------------------------------------------------------ tree format
PRIM = {"integer": "brigadier:integer", "float": "brigadier:float", "double": "brigadier:double", "long": "brigadier:long",
        "bool": "brigadier:bool"}


def normalize(n):
    """Newer mcmeta trees describe arguments as {'argument': {'type': ...}}; convert to parser/properties."""
    if "argument" in n and "parser" not in n:
        a = dict(n.pop("argument"))
        t = a.pop("type")
        base = t.replace("minecraft:", "")
        if base in PRIM:
            n["parser"] = PRIM[base]
        elif base in ("word", "string", "greedy_string"):
            n["parser"] = "brigadier:string"
            a["type"] = {"word": "word", "string": "phrase", "greedy_string": "greedy"}[base]
        else:
            n["parser"] = t
        if "players_only" in a:
            a["type"] = "players" if a.pop("players_only") else "entities"
        if "single_result" in a:
            a["amount"] = "single" if a.pop("single_result") else "multiple"
        n["properties"] = a
    for c in n.get("children", {}).values():
        normalize(c)
    return n


# ------------------------------------------------------------------ driver
MACRO_SAMPLES = {
    "x": "1234", "y": "70", "z": "-5678", "r": "29999968", "t": "10", "title": "Somewhere new", "dx": "12", "dy": "64",
    "dz": "-40", "dim": "the Overworld", "dist": "1500", "where": "anywhere inside the world border", "half": "29999984",
    "protect": "10", "s_join": "on", "s_beds": "always drift", "s_shuffle": "off", "join": "1b", "beds": "0b", "shuffle": "0b", "radius": "0", "near": "3000", "cx": "0",
    "cz": "0", "mode": "0", "coords": "1b", "s_mode": "anywhere in the world area", "area": "the whole world border", "s_coords": "on", "n_mode": "1", "n_radius": "10000000", "near_up": "3500", "near_dn": "2500", "prot_up": "15", "prot_dn": "5", "n_join": "0b", "n_beds": "1b", "n_shuffle": "1b", "n_coords": "0b", "key": "near", "value": "3000", "blocks": "5000", "s": "-", "m": "1", "k": "5", "u": "20", "kp": "00", "up": "0", "fx": "1.234", "fy": "70", "fz": "-5.678", "fdx": "12", "fdy": "64", "fdz": "-40", "cnt": "3", "far": "1.500", "to": "1000", "minutes": "30",
}


def main():
    pack, treef = sys.argv[1], sys.argv[2]
    regf = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else None
    legacy = "--legacy-text" in sys.argv
    samples = dict(MACRO_SAMPLES)
    for a in sys.argv:
        if a.startswith("--sample="):
            k, v = a[9:].split("=", 1)
            samples[k] = open(v).read().strip() if v.startswith("@") is False and os.path.exists(v) else v
    tree = normalize(json.load(open(treef)))
    regs = json.load(open(regf)) if regf else None
    functions = set()
    files = []
    for root, _, fs in os.walk(pack):
        for f in fs:
            p = os.path.join(root, f)
            m = re.search(r"data/([^/]+)/functions?/(.+)\.mcfunction$", p)
            if m:
                functions.add(f"{m.group(1)}:{m.group(2)}")
                files.append(p)
    total = bad = 0
    ctx = Ctx(legacy, regs, functions, [])
    ctx.tree = tree
    ctx.pack = pack
    # storage sample for the settings dialog (whatever ui/build stores)
    for p in sorted(files):
        lines = open(p, encoding="utf-8").read().split("\n")
        for n, line in enumerate(lines, 1):
            line = line.rstrip()
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            total += 1
            cmd = line
            if cmd.startswith("$"):
                cmd = cmd[1:]

                def sub(m):
                    k = m.group(1)
                    if k not in samples:
                        ctx.errs.append(f"no sample for macro key {k}")
                        return "0"
                    return samples[k]
                cmd = re.sub(r"\$\(([A-Za-z0-9_]+)\)", sub, cmd)
            before = len(ctx.errs)
            ok = walk_children(tree, tree, cmd, 0, ctx, 0)
            errs = ctx.errs[before:]
            del ctx.errs[before:]
            if not ok or errs:
                bad += 1
                rel = os.path.relpath(p, pack)
                print(f"FAIL {rel}:{n}: {line[:200]}")
                for e in errs:
                    print(f"     - {e}")
                if not ok:
                    print("     - command does not parse against the tree")
    # dialogs in data/*/dialog
    for root, _, fs in os.walk(pack):
        for f in fs:
            if f.endswith(".json") and "/dialog/" in root.replace("\\", "/") + "/" and "/tags/" not in root:
                p = os.path.join(root, f)
                before = len(ctx.errs)
                check_dialog(json.load(open(p)), ctx, os.path.relpath(p, pack))
                for e in ctx.errs[before:]:
                    print("FAIL", e)
                    bad += 1
                del ctx.errs[before:]
    print(f"{total} commands checked, {bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
