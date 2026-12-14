"""Desmembra os dois ZIPs unificados em quatro distribuições independentes."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from gw2_cursors_familias import EDITIONS, ROOT


def check_kit(kit, slug, title):
    root = "divine-prisma-kit/_arquivos/"
    folder = f"{root}divine-prisma-{slug}/"
    manifest = json.loads(kit.read(folder+"hotspots.json"))
    assert len(manifest) == 1600
    for key in manifest:
        assert folder+key in kit.NameToInfo
    manual = [key for key in kit.namelist() if key.startswith(root+"manual (sem script)/"+title+"/")]
    assert len(manual) == 80
    for key in manual:
        entries = json.loads(kit.read(key))["cursors"]
        assert len({entry["cursor_id"] for entry in entries}) == 49
        for entry in entries:
            path = entry["file_path"]
            prefix = f"addons/CustomCursors/cursors/divine-prisma-{slug}/"
            assert path.startswith(prefix)
            info = manifest[path[len(prefix):]]
            assert info["hotspot"] == [entry["hotspot_x"], entry["hotspot_y"]]
            assert info["size"] == entry["height"] == entry["width"]


def separate(kit, cur, slug, title, target):
    check_kit(kit, slug, title)
    base = "divine-prisma-kit/"
    keep = ("_arquivos/instalador/", f"_arquivos/divine-prisma-{slug}/",
            f"_arquivos/manual (sem script)/{title}/", f"_arquivos/previas/{title}/")
    tmp = target.with_suffix(".tmp")
    with ZipFile(tmp, "w", ZIP_DEFLATED, compresslevel=4) as output:
        for key in kit.namelist():
            rel = key.removeprefix(base)
            if not (rel.startswith(keep) or rel == f"previa-{slug}.png"
                    or ("/" not in rel and rel.endswith((".txt", ".bat")))):
                continue
            data = kit.read(key)
            if rel in ("LEIA-ME.txt", "README.txt"):
                lines = data.decode("utf-8-sig").splitlines()
                lines = [line for line in lines if "cursors\\divine-prisma" not in line
                         or f"cursors\\divine-prisma-{slug}\\" in line]
                data = ("\r\n".join(lines)+"\r\n").replace("divine-prisma-kit.zip", target.name).encode("utf-8-sig")
            output.writestr(f"divine-prisma-{slug}/"+rel, data)
        for key in cur.namelist():
            prefix = f"divine-prisma-cur/{title}/"
            if key.startswith(prefix):
                output.writestr(f"divine-prisma-{slug}/YoloMouse/"+key[len(prefix):], cur.read(key))
    with ZipFile(tmp) as archive:
        assert archive.testzip() is None
        assert sum(key.endswith(".cur") for key in archive.namelist()) == 1920
        assert sum(key.endswith("/settings.json") for key in archive.namelist()) == 80
    tmp.replace(target)


if __name__ == "__main__":
    dist = ROOT / "dist"
    out = dist / "edicoes"
    out.mkdir(exist_ok=True)
    hashes = []
    with ZipFile(dist/"divine-prisma-kit.zip") as kit, ZipFile(dist/"divine-prisma-cur.zip") as cur:
        for slug, (title, *_) in EDITIONS.items():
            target = out / f"divine-prisma-{slug}.zip"
            separate(kit, cur, slug, title, target)
            digest = hashlib.sha256(target.read_bytes()).hexdigest().upper()
            hashes.append(f"{digest}  {target.name}")
            print(title, digest, flush=True)
    (out/"SHA256.txt").write_text("\n".join(hashes)+"\n", encoding="ascii")

    combined = (dist/"SHA256.txt").read_text(encoding="ascii").splitlines()
    combined = [line for line in combined if line.endswith(("  divine-prisma-kit.zip", "  divine-prisma-cur.zip"))]
    (dist/"SHA256.txt").write_text("\n".join(combined + hashes)+"\n", encoding="ascii")
