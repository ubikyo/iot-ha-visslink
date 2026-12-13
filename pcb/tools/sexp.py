"""Parseur / sérialiseur S-expression minimal pour fichiers KiCad."""
import re
class Sym(str):
    pass
_tok = re.compile(r'\s*(\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+)')
def parse(text):
    stack, cur = [], []
    for m in _tok.finditer(text):
        t = m.group(1)
        if t == '(':
            stack.append(cur); cur = []
        elif t == ')':
            last = cur; cur = stack.pop(); cur.append(last)
        elif t.startswith('"'):
            cur.append(t[1:-1].replace('\\n', '\n').replace('\\"', '"').replace('\\\\', '\\'))
        else:
            cur.append(Sym(t))
    return cur
def dump(x, ind=0):
    if isinstance(x, list):
        if all(not isinstance(i, list) for i in x):
            return "(" + " ".join(dump(i) for i in x) + ")"
        s = "(" + " ".join(dump(i) for i in x if not isinstance(i, list) and x.index(i) < 3)
        parts = ["(" + dump(x[0])]
        for i in x[1:]:
            if isinstance(i, list):
                parts.append("\n" + "\t" * (ind + 1) + dump(i, ind + 1))
            else:
                parts.append(" " + dump(i))
        return "".join(parts) + ")"
    if isinstance(x, Sym):
        return str(x)
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, (int, float)):
        return ("%.4f" % x).rstrip("0").rstrip(".") if isinstance(x, float) else str(x)
    return '"' + str(x).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]
def find1(node, key):
    r = find(node, key); return r[0] if r else None
