"""Build downloadable examples from the bundled native geometry."""
import json
from threading import Lock
from studio import CATALOG, compose, svg, pptx_bytes

LOCK = Lock()

def ensure_examples(root):
    folder = root / "generated"
    with LOCK:
        catalog_file = folder / "catalog.json"
        if catalog_file.is_file():
            return json.loads(catalog_file.read_text(encoding="utf8"))
        folder.mkdir(exist_ok=True)
        items = []
        for template in CATALOG:
            key = "demo-" + template["id"]
            shapes = compose(template["id"], "ocean", {})
            (folder / (key+".svg")).write_text(svg(shapes), encoding="utf8")
            (folder / (key+".pptx")).write_bytes(pptx_bytes(shapes))
            items.append(dict(id=key, group="00", title=template["name"], example=True,
                              native=sum(bool(s[4]) for s in shapes),
                              text=sum(bool(s[5]) for s in shapes), patches=0,
                              preview="/examples/"+key+".svg", download="/examples/"+key+".pptx"))
        catalog = dict(items=items, duplicates={})
        catalog_file.write_text(json.dumps(catalog,ensure_ascii=False),encoding="utf8")
        return catalog
