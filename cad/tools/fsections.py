import adsk.core, adsk.fusion, json, os
ST = os.path.join(os.path.dirname(__file__) if "__file__" in dir() else "/tmp", "an_state.json")
def run(_c):
    app = adsk.core.Application.get()
    for i in range(app.documents.count):
        if app.documents.item(i).name == "Boîtier Optolink ESP-12S": app.documents.item(i).activate()
    assert app.activeDocument.name == "Boîtier Optolink ESP-12S"
    d = adsk.fusion.Design.cast(app.activeProduct)
    st = "/private/tmp/claude-501/-Users-jquintard-Les-Manufactures-00---Claude/1ac841fe-57da-4535-bd45-f349c8581e44/scratchpad/an_state.json"
    if os.path.exists(st):
        s = json.load(open(st))
        for a in d.analyses:
            if a.name in s: a.isLightBulbOn = s[a.name]
        os.remove(st); print("sections restaurées")
    else:
        json.dump({a.name: a.isLightBulbOn for a in d.analyses}, open(st, "w"))
        for a in d.analyses: a.isLightBulbOn = False
        print("sections masquées")
