"""Génère un .kicad_sch à partir d'un module netlist (PARTS, POWER_NETS, FLAGS, TEXTS)."""
import importlib, math, sys, uuid
from sexp import Sym as S, dump, find, find1
from kicadlib import get_symbol, pins

def U(): return str(uuid.uuid4())
def eff(size=1.27, justify=None, hide=False):
    e = [S("effects"), [S("font"), [S("size"), size, size]]]
    if justify: e.append([S("justify")] + [S(j) for j in justify])
    if hide: e.append([S("hide"), S("yes")])
    return e
def prop(name, val, x, y, hide=False, ang=0, justify=None):
    return [S("property"), name, val, [S("at"), x, y, ang], eff(hide=hide, justify=justify)]
def r(v): return round(v / 1.27) * 1.27

def build(mod, project, title, rev, date):
    m = importlib.import_module(mod)
    import kicadlib, os
    for k, v in getattr(m, "PROJLIB", {}).items(): kicadlib.PROJLIB[k] = v
    root = U()
    libsyms, items = {}, []
    def need(lib_id):
        if lib_id not in libsyms:
            l, n = lib_id.split(":")
            s = get_symbol(l, n); s[1] = lib_id
            libsyms[lib_id] = s
        return libsyms[lib_id]
    pwr_count = [0]
    def place(lib_id, ref, value, x, y, rot=0, fp="", lcsc=None, extra=None, is_power=False, dnp=False):
        sym = need(lib_id)
        inst = [S("symbol"), [S("lib_id"), lib_id], [S("at"), x, y, rot], [S("unit"), 1],
                [S("exclude_from_sim"), S("no")], [S("in_bom"), S("no") if is_power else S("yes")], [S("on_board"), S("no") if is_power else S("yes")],
                [S("dnp"), S("yes") if dnp else S("no")], [S("uuid"), U()]]
        if is_power:
            inst.append(prop("Reference", ref, x, y + 3, hide=True))
            inst.append(prop("Value", value, x, y + (3.5 if "GND" in value else -3.5)))
        else:
            for pn, pv in (("Reference", ref), ("Value", value)):
                lp = [c for c in find(sym, "property") if c[1] == pn][0]
                at = find1(lp, "at"); e = find1(lp, "effects"); j = find1(e, "justify") if e else None
                inst.append(prop(pn, pv, round(x + float(at[1]), 2), round(y - float(at[2]), 2), ang=float(at[3]) if len(at) > 3 else 0,
                                 justify=[str(v) for v in j[1:]] if j else None))
        inst.append(prop("Footprint", fp, x, y, hide=True))
        inst.append(prop("Datasheet", "~", x, y, hide=True))
        if lcsc: inst.append(prop("LCSC", lcsc, x, y, hide=True))
        for p in pins(sym):
            inst.append([S("pin"), p[0], [S("uuid"), U()]])
        inst.append([S("instances"), [S("project"), project, [S("path"), "/" + root, [S("reference"), ref], [S("unit"), 1]]]])
        items.append(inst)
        return sym
    def pwr(net, x, y, outward):
        pwr_count[0] += 1
        lib_id = m.POWER_NETS[net]
        base = 270 if net == "GND" else 90
        rot = (outward - base) % 360
        place(lib_id, "#PWR%03d" % pwr_count[0], net, x, y, rot, is_power=True)

    for part in m.PARTS:
        ref, lib_id, value, fp, lcsc, (x, y), conn = part[:7]
        opts = part[7] if len(part) > 7 else {}
        x, y = r(x), r(y)
        sym = place(lib_id, ref, value, x, y, 0, fp, lcsc, dnp=opts.get("dnp", False))
        done = set()
        for num, name, px, py, ang, ln, typ, unit in pins(sym):
            ax, ay = round(x + px, 2), round(y - py, 2)
            net = conn.get(num, "__missing__")
            if net == "__missing__":
                raise SystemExit("pin %s.%s non affectée" % (ref, num))
            if (ax, ay) in done: continue
            done.add((ax, ay))
            if net is None:
                items.append([S("no_connect"), [S("at"), ax, ay], [S("uuid"), U()]]); continue
            o = (ang + 180) % 360
            dx, dy = round(math.cos(math.radians(o))), -round(math.sin(math.radians(o)))
            ex, ey = round(ax + dx * 2.54, 2), round(ay + dy * 2.54, 2)
            items.append([S("wire"), [S("pts"), [S("xy"), ax, ay], [S("xy"), ex, ey]], [S("stroke"), [S("width"), 0], [S("type"), S("default")]], [S("uuid"), U()]])
            if net in m.POWER_NETS:
                pwr(net, ex, ey, o)
            else:
                lang = {0: 0, 180: 180, 90: 90, 270: 270}[int(o)]
                just = ["left", "bottom"] if lang in (0, 90) else ["right", "bottom"]
                items.append([S("label"), net, [S("at"), ex, ey, lang], eff(justify=just), [S("uuid"), U()]])
    for net, (x, y) in m.FLAGS:
        x, y = r(x), r(y)
        pwr_count[0] += 1
        place("power:PWR_FLAG", "#FLG%02d" % pwr_count[0], "PWR_FLAG", x, y, 0, is_power=True)
        items.append([S("wire"), [S("pts"), [S("xy"), x, y], [S("xy"), x, round(y + 2.54, 2)]], [S("stroke"), [S("width"), 0], [S("type"), S("default")]], [S("uuid"), U()]])
        pwr(net, x, round(y + 2.54, 2), 270)
    for txt, (x, y) in m.TEXTS:
        items.append([S("text"), txt, [S("exclude_from_sim"), S("no")], [S("at"), x, y, 0], eff(size=1.8, justify=["left", "bottom"]), [S("uuid"), U()]])
    doc = [S("kicad_sch"), [S("version"), 20250114], [S("generator"), "eeschema"], [S("generator_version"), "9.0"], [S("uuid"), root],
           [S("paper"), "A3"], [S("title_block"), [S("title"), title], [S("date"), date], [S("rev"), rev], [S("company"), "Viessmann Optolink ESPHome"]],
           [S("lib_symbols")] + list(libsyms.values())] + items + [[S("sheet_instances"), [S("path"), "/", [S("page"), "1"]]], [S("embedded_fonts"), S("no")]]
    return dump(doc) + "\n", root

if __name__ == "__main__":
    mod, out, project, title, rev, date = sys.argv[1:7]
    txt, root = build(mod, project, title, rev, date)
    open(out, "w").write(txt)
    open(out + ".rootuuid", "w").write(root)
    print("écrit", out)
