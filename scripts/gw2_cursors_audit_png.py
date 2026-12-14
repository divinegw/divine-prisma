from pathlib import Path
from PIL import Image
import json, sys, zipfile
root=Path(sys.argv[1])
manifest=json.loads((root/"hotspots.json").read_text(encoding="utf-8"))
types={p.split("/")[0] for p in manifest}
assert len(types)==20 and len(manifest)==1400
assert len(list(root.glob("*/*.png")))==1400
for rel,info in manifest.items():
    with Image.open(root/rel) as im:
        n=info["size"]
        assert im.mode=="RGBA" and im.size==(n,n),rel
        assert im.getchannel("A").getextrema()==(0,255),rel
        assert all(0<=v<n for v in info["hotspot"]),rel
        im.load()
dest=root.parent/"divine-prisma-png.zip"
with zipfile.ZipFile(dest,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for rel in sorted(manifest):
        z.write(root/rel,rel)
    for extra in ("hotspots.json","_previa.png"):
        z.write(root/extra,extra)
with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None and len(z.namelist())==1402
print(f"{len(manifest)} PNGs validados; ZIP: {dest}")
