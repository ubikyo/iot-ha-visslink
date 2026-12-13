def run(_c):
    for comp_name, names in (("Capot", ["Capot - fente jack (1)"]), ("Fond", ["Fond - logements (1)", "Fond - passages broches jack (1)"])):
        c = get_comp(comp_name)
        for n in names:
            f = c.features.itemByName(n)
            if f: f.deleteMe(); print("supprimé", n)
