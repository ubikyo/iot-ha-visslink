import copy, os
from sexp import parse, find, find1, Sym
SYMDIR = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"
_cache = {}
PROJLIB = {}   # nom -> chemin .kicad_sym du projet
def lib(name):
    if name not in _cache:
        path = PROJLIB.get(name) or os.path.join(SYMDIR, name + ".kicad_sym")
        _cache[name] = parse(open(path).read())[0]
    return _cache[name]
def get_symbol(libname, symname):
    L = lib(libname)
    for s in find(L, "symbol"):
        if s[1] == symname:
            s = copy.deepcopy(s)
            ext = find1(s, "extends")
            if ext:
                base = get_symbol(libname, ext[1])
                # propriétés de l'enfant remplacent celles du parent
                props = {p[1]: p for p in find(s, "property")}
                out = [Sym("symbol"), symname]
                for c in base[2:]:
                    if isinstance(c, list) and c[0] == "property" and c[1] in props:
                        out.append(props.pop(c[1]))
                    elif isinstance(c, list) and c[0] == "symbol":
                        c = copy.deepcopy(c); c[1] = c[1].replace(ext[1], symname, 1); out.append(c)
                    else:
                        out.append(c)
                for p in props.values(): out.append(p)
                s = out
            return s
    raise KeyError(symname)
def pins(sym):
    """[(number, name, x, y, angle, length, type, unit)]"""
    res = []
    for sub in find(sym, "symbol"):
        unit = int(sub[1].split("_")[-2])
        for p in find(sub, "pin"):
            at = find1(p, "at"); ln = find1(p, "length")
            res.append((find1(p, "number")[1], find1(p, "name")[1], float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0, float(ln[1]), str(p[1]), unit))
    return res
if __name__ == "__main__":
    import sys
    for spec in sys.argv[1:]:
        l, n = spec.split(":")
        s = get_symbol(l, n)
        fp = [p[2] for p in find(s, "property") if p[1] == "Footprint"]
        print("==", spec, fp)
        for p in sorted(pins(s), key=lambda p: (p[7], p[0])): print("   ", p)
