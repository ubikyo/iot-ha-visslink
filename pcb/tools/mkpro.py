import json, sys, copy
src, dst, name = sys.argv[1:4]
d = json.load(open(src))
d["meta"]["filename"] = name + ".kicad_pro"
ns = d["net_settings"]
pw = copy.deepcopy(ns["classes"][0]); pw.update(name="Power", priority=0, track_width=0.4, via_diameter=0.7, via_drill=0.35)
ns["classes"] = [ns["classes"][0], pw]
ns["netclass_patterns"] = [{"netclass": "Power", "pattern": p} for p in ("GND", "+3V3", "VBUS")]
d["board"]["design_settings"]["rules"]["min_track_width"] = 0.15
d.setdefault("sheets", []); d["sheets"] = [[ "", "Root" ]] if not d["sheets"] else d["sheets"]
d["boards"] = []; d["text_variables"] = {}
json.dump(d, open(dst, "w"), indent=2)
