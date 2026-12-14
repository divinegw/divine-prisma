r"""Monta o kit de lançamento do Divine Prisma.

Saída em <dist>:
  divine-prisma-kit\          pasta do kit (instalador Nexus/Custom Cursors)
    Instalar.bat             abre a janela do instalador (edição, aparência, cor e tamanho)
    Desinstalar.bat          desinstalador de linha de comando
    _arquivos\               pacote PNG, scripts, prévias por cor e settings.json manuais
  divine-prisma-kit.zip      o mesmo, zipado
  divine-prisma-cur.zip      os .cur por cor (YoloMouse e afins), se existirem
  SHA256.txt                 hashes dos ZIPs

uso: python gw2_cursors_build_kit.py <pack clássico> <kit fonte> <dist> [--espectral-pack <pack>] [--bronze-pack <pack>]
"""
import argparse, hashlib, json, os, shutil, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("pack")
parser.add_argument("src")
parser.add_argument("dist")
parser.add_argument("--so-previas", action="store_true")
parser.add_argument("--magia-espectral", action="store_true")
parser.add_argument("--espectral-pack")
parser.add_argument("--bronze-pack")
parser.add_argument("--familias", type=Path, help="Raiz dos packs Orquídea, Celestial, Eclipse Celestial e Lótus Ancestral")
args = parser.parse_args()
PACK, SRC, DIST = args.pack, args.src, args.dist
ESPECTRAL = args.magia_espectral
UNIFICADO = bool(args.espectral_pack or args.bronze_pack or args.familias)
if ESPECTRAL and UNIFICADO:
    parser.error("--magia-espectral é para montar somente a edição Magia espectral")
PACK_NAME = "divine-prisma-magia-espectral" if ESPECTRAL else "divine-prisma"
EDICOES = [(PACK, PACK_NAME, "Magia espectral" if ESPECTRAL else "Clássico")]
if args.espectral_pack:
    EDICOES.append((args.espectral_pack, "divine-prisma-magia-espectral", "Magia espectral"))
if args.bronze_pack:
    EDICOES.append((args.bronze_pack, "divine-prisma-bronze-esmaltado", "Bronze esmaltado"))
if args.familias:
    from gw2_cursors_familias import EDITIONS
    for slug, (title, *_) in EDITIONS.items():
        EDICOES.append((args.familias / slug, f"divine-prisma-{slug}", title))
CORES = [("roxo", "Roxo"), ("ciano", "Ciano"), ("dourado", "Dourado"), ("prata", "Prata"), ("perola", "Pérola"),
         ("rosa", "Rosa"), ("verde", "Verde"), ("vermelho", "Vermelho")]
TAMANHOS = [32, 48, 64, 96, 128]
KIT = os.path.join(DIST, f"{PACK_NAME}-kit")
ARQ = os.path.join(KIT, "_arquivos")
PREVIA_GERAL = "previa.png" if ESPECTRAL else "previa-todas-as-cores.png"


def write(path, text, enc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding=enc, newline="\r\n") as f:
        f.write(text)


# ---------------------------------------------------------------- prévia por cor
def fonte(tam, negrito=False):
    for nome in (("segoeuib.ttf", "arialbd.ttf") if negrito else ("segoeui.ttf", "arial.ttf")):
        try:
            return ImageFont.truetype(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", nome), tam)
        except OSError:
            pass
    return ImageFont.load_default()


def cursor(pack, tipo, variante, tam):
    with Image.open(os.path.join(pack, tipo, f"gw2-{tipo}-{variante}-{tam}.png")) as img:
        return img.convert("RGBA")


def previa(pack, edicao, cor, nome, destino):
    """Prévia de um pacote de cor: os 5 tamanhos e os 20 desenhos (normal e com brilho)."""
    tipos = sorted(p.name for p in Path(pack).iterdir() if p.is_dir() and not p.name.startswith("."))
    W, M = 1240, 32
    ESCURO, CLARO, FUNDO = (52, 62, 76), (196, 186, 160), (30, 33, 38)
    TXT, SUB = (236, 236, 236), (160, 166, 174)
    f_tit, f_sec, f_txt, f_peq = fonte(34, True), fonte(20, True), fonte(16), fonte(13)
    col, cel = 7, (W - 2 * M - 24 - 2 * 12) // 14  # 7 colunas por painel, 2 painéis (+12 de borda cada)
    linhas = -(-len(tipos) // col)
    alt_tam = 128 + 64
    H = M + 80 + 40 + alt_tam * 2 + 30 + 40 + linhas * (cel + 22) + M + 30
    img = Image.new("RGB", (W, H), FUNDO)
    d = ImageDraw.Draw(img)
    y = M
    d.text((M, y), f"Divine Prisma · {edicao} · {nome}", font=f_tit, fill=TXT)
    d.text((M, y + 46), "20 desenhos · versão normal e com brilho · 5 tamanhos · para o Custom Cursors (Nexus)",
           font=f_txt, fill=SUB)
    y += 80 + 20

    # tamanhos reais, num painel escuro (normal) e num claro (brilho)
    d.text((M, y), "Tamanhos (em pixels reais)", font=f_sec, fill=TXT)
    y += 36
    # cada bloco ocupa a largura de dois cursores daquele tamanho; a sobra vira espaço igual entre eles
    blocos = [max(2 * t + 8, 110) for t in TAMANHOS]
    gap = (W - 2 * M - sum(blocos)) / (len(TAMANHOS) + 1)
    for i, (variante, fundo, cor_txt) in enumerate(((cor, ESCURO, TXT), (f"{cor}-brilho", CLARO, (40, 34, 24)))):
        y0 = y + i * alt_tam
        d.rectangle([M, y0, W - M, y0 + alt_tam - 8], fill=fundo)
        x0 = M + gap
        for t, b in zip(TAMANHOS, blocos):
            xi = x0 + (b - (2 * t + 8)) / 2
            for k, tipo in enumerate(("seta", "mao-aberta")):
                c = cursor(pack, tipo, variante, t)
                img.paste(c, (int(xi + k * (t + 8)), y0 + 14 + (128 - t)), c)
            rot = f"{t} px" + (" · brilho" if i else "")
            d.text((x0 + (b - d.textlength(rot, font=f_txt)) / 2, y0 + alt_tam - 40), rot, font=f_txt, fill=cor_txt)
            x0 += b + gap
    y += alt_tam * 2 + 22

    # todos os desenhos em 64 px
    d.text((M, y), "Todos os desenhos (64 px) — à esquerda normal, à direita com brilho", font=f_sec, fill=TXT)
    y += 36
    pw = (W - 2 * M - 24) // 2
    for p, (variante, fundo, cor_txt) in enumerate(((cor, ESCURO, SUB), (f"{cor}-brilho", CLARO, (70, 62, 46)))):
        x0 = M + p * (pw + 24)
        cx_base = x0 + (pw - col * cel) // 2
        d.rectangle([x0, y, x0 + pw, y + linhas * (cel + 22) + 8], fill=fundo)
        for n, tipo in enumerate(tipos):
            cx, cy = cx_base + (n % col) * cel, y + 6 + (n // col) * (cel + 22)
            c = cursor(pack, tipo, variante, 64)
            img.paste(c, (cx + (cel - 64) // 2, cy), c)
            w = d.textlength(tipo, font=f_peq)
            d.text((cx + (cel - w) / 2, cy + 66), tipo, font=f_peq, fill=cor_txt)
    y += linhas * (cel + 22) + 20
    d.text((M, y), "Seta de inimigo em vermelho · Seta de aliado em verde opcional · github.com/divinegw/divine-prisma",
           font=f_peq, fill=SUB)
    img.save(destino, optimize=True)


def pasta_previa(root, edicao):
    return Path(root, "previas", edicao) if UNIFICADO else Path(root, "previas")


def arquivo_previa(pack_name):
    if UNIFICADO:
        slug = "classico" if pack_name == "divine-prisma" else pack_name.removeprefix("divine-prisma-")
        return f"previa-{slug}.png"
    return PREVIA_GERAL


if args.so_previas:
    for pack, _, edicao in EDICOES:
        pasta = pasta_previa(DIST, edicao)
        pasta.mkdir(parents=True, exist_ok=True)
        for cor, nome in CORES:
            previa(pack, edicao, cor, nome, pasta / f"previa-{cor}.png")
    raise SystemExit()

# Impede que saídas obsoletas de uma edição anterior voltem aos ZIPs.
for pack, _, title in EDICOES:
    folder = Path(pack)
    entries = json.loads((folder / "hotspots.json").read_text(encoding="utf8"))
    actual = {f.relative_to(folder).as_posix() for f in folder.glob("*/*.png")}
    if len(entries) != 1600 or set(entries) != actual:
        raise SystemExit(f"{title}: confira os 20 desenhos e os 1.600 PNGs antes de empacotar.")
cur_root = Path(DIST, f"{PACK_NAME}-cur")
if cur_root.is_dir():
    expected = set()
    for _, _, title in EDICOES:
        folder = cur_root / title if UNIFICADO else cur_root
        manifest = json.loads((folder / "hotspots-cur.json").read_text(encoding="utf8"))
        if len(manifest) != 1920:
            raise SystemExit(f"{title}: gere os 1.920 arquivos .cur antes de empacotar.")
        expected.update(folder / name for name in manifest)
    if expected != set(cur_root.rglob("*.cur")):
        raise SystemExit("Há arquivos .cur ausentes ou antigos. Gere uma distribuição em uma pasta limpa.")


# ---------------------------------------------------------------- kit
if os.path.isdir(KIT):
    target = Path(KIT).resolve()
    if target != Path(DIST).resolve() / f"{PACK_NAME}-kit":
        raise SystemExit(f"Pasta do kit fora do destino: {target}")
    shutil.rmtree(KIT)
for pack, pack_name, _ in EDICOES:
    shutil.copytree(pack, os.path.join(ARQ, pack_name), ignore=shutil.ignore_patterns(".*"))
    shutil.copy(Path(pack, "_previa.png"), Path(KIT, arquivo_previa(pack_name)))

# scripts: PowerShell 5.1 precisa de BOM para ler acentos em UTF-8
for name in os.listdir(os.path.join(SRC, "_instalador")):
    if name == "fonts":
        shutil.copytree(Path(SRC, "_instalador", name), Path(ARQ, "instalador", name))
        continue
    if name.endswith(".png"):  # emblema da janela / window emblem
        os.makedirs(os.path.join(ARQ, "instalador"), exist_ok=True)
        shutil.copy(os.path.join(SRC, "_instalador", name), os.path.join(ARQ, "instalador", name))
        continue
    text =open(os.path.join(SRC, "_instalador", name), encoding="utf-8-sig").read()
    write(os.path.join(ARQ, "instalador", name), text, "utf-8-sig" if name.endswith(".ps1") else "utf-8")
for name in ("LEIA-ME.txt", "README.txt", "LICENSE.txt"):
    original = "MAGIA-ESPECTRAL.txt" if ESPECTRAL and name != "LICENSE.txt" else name
    write(os.path.join(KIT, name), open(os.path.join(SRC, original), encoding="utf-8-sig").read(), "utf-8-sig")

# settings.json pronto por cor e tamanho (instalação manual, no estilo dos packs do Discord do Raidcore).
# Substitui o settings.json inteiro: é a alternativa para quem não quer rodar script.
mapa = json.load(open(os.path.join(SRC, "_instalador", "mapa.json"), encoding="utf-8"))["cursores"]
GENERAL = {"enable_combat_cursor": False, "enable_hotspot_preview": False, "enable_nexus_cursor": False,
           "link_width_height_inputs": True, "toggle_debug_window": False}
EMPTY = {"file_format": 0, "file_path": "", "height": 0, "hotspot_x": 0, "hotspot_y": 0, "width": 0}


ESCALA_SEM_HALO = 0.8  # igual a comum.ps1: sem halo (contraste Desligado) usa 80% do tamanho


def manual(hot, pack_name, cor, tam, contorno):
    """Mesma regra do Install-Pack (comum.ps1), com a seta de aliado na cor escolhida."""
    cursors = []
    for m in mapa:
        v = m["variante"]
        for pref in ("cor", "aliado"):
            if v.startswith(pref):
                v = cor + v[len(pref):]
        if contorno is not None:
            v = v.removesuffix("-brilho") + ("-brilho" if contorno == "Contorno branco" else "")
        rel = f'{m["tipo"]}/gw2-{m["tipo"]}-{v}-{tam}.png'
        hx, hy = hot[rel]["hotspot"]
        lado = round(tam * ESCALA_SEM_HALO) if contorno is None and m["modo"] == "desligado" else tam
        k = lado / tam
        cursors.append({"cursor_id": m["id"], "file_format": 1,
                        "file_path": f"addons/CustomCursors/cursors/{pack_name}/{rel}",
                        "height": lado, "hotspot_x": round(hx * k), "hotspot_y": round(hy * k), "width": lado})
    return {"cursors": sorted(cursors, key=lambda c: c["cursor_id"]), "general": GENERAL,
            "hidden_cursors": [], "special_cursors": [dict(cursor_id=i, **EMPTY) for i in (10, 11)]}


# Se o ZIP não foi extraído, o Windows roda o .bat sozinho numa pasta temporária
# e _arquivos não existe: avisa em vez de falhar calado. Só ASCII no .bat.
FALTA = ('if not exist "%~dp0_arquivos\\instalador\\comum.ps1" (\n'
         '  echo.\n'
         '  echo Extraia o ZIP inteiro antes: botao direito no ZIP ^> Extrair tudo.\n'
         '  echo Extract the whole ZIP first: right-click the ZIP ^> Extract All.\n'
         '  echo.\n  pause\n  exit /b 1\n)\n')
write(os.path.join(KIT, "Instalar.bat"),
      "@echo off\n" + FALTA +
      'start "" powershell -NoProfile -ExecutionPolicy Bypass -STA -WindowStyle Hidden '
      '-File "%~dp0_arquivos\\instalador\\janela.ps1"\n', "ascii")
write(os.path.join(KIT, "Desinstalar.bat"),
      "@echo off\n" + FALTA +
      'powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0_arquivos\\instalador\\desinstalar.ps1" -ApagarPasta\n'
      "pause\n", "ascii")

for pack, pack_name, edicao in EDICOES:
    pasta = pasta_previa(ARQ, edicao)
    pasta.mkdir(parents=True, exist_ok=True)
    hot = json.loads(Path(pack, "hotspots.json").read_text(encoding="utf-8"))
    for cor, nome in CORES:
        previa(pack, edicao, cor, nome, pasta / f"previa-{cor}.png")
        for t in TAMANHOS:
            for contorno in (("Normal", "Contorno branco") if UNIFICADO else (None,)):
                d = Path(ARQ, "manual (sem script)")
                if contorno is not None:
                    d = d / edicao / contorno
                d = d / nome / f"{t} px"
                d.mkdir(parents=True, exist_ok=True)
                with (d / "settings.json").open("w", encoding="utf-8", newline="\n") as f:
                    json.dump(manual(hot, pack_name, cor, t, contorno), f, indent="\t", ensure_ascii=False)


# ---------------------------------------------------------------- ZIPs
def zipdir(folder, zpath, root_name):
    temp = Path(zpath + ".tmp")
    try:
        with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for base, dirs, files in os.walk(folder):
                dirs.sort()
                for fn in sorted(files):
                    full = os.path.join(base, fn)
                    z.write(full, os.path.join(root_name, os.path.relpath(full, folder)))
        temp.replace(zpath)
    finally:
        temp.unlink(missing_ok=True)


CUR_README = r"""Divine Prisma: cursores .cur / .cur cursors
===========================================

Uma pasta por cor (Ciano, Dourado, Prata, Pérola, Rosa, Roxo, Verde, Vermelho).
Dentro de cada uma:

  previa-<cor>.png      os desenhos daquela cor e os 5 tamanhos
  32 px\ ... 128 px\    os 40 cursores (20 desenhos, normal e "-brilho")
                        num tamanho só
  todos os tamanhos\    os mesmos 40, cada .cur com os 5 tamanhos dentro;
                        o programa escolhe o tamanho mais próximo

"-brilho" = versão com borda branca (como o cursor de alto contraste do jogo).
Cada .cur já traz o ponto de clique certo.

YoloMouse: não há instalador, porque o YoloMouse escolhe cada cursor dentro do
jogo. Copie a pasta do tamanho que quiser (ex.: Verde\48 px) para a pasta de
cursores do YoloMouse e, no jogo, aperte Ctrl+Alt+C sobre cada cursor para
escolher o desenho. Ainda não testado dentro do YoloMouse.

One folder per colour (roxo purple, ciano cyan, dourado gold, prata silver, perola pearl,
rosa pink, verde green, vermelho red), each with a preview, one subfolder per
size (32-128 px) and "todos os tamanhos" (all sizes in each .cur).
"-brilho" = glow (white outline). For YoloMouse: copy the size folder you want
into YoloMouse's cursor folder and press Ctrl+Alt+C in game over each cursor to
pick it. Not yet tested inside YoloMouse.

https://github.com/divinegw/divine-prisma
Desenhos / artwork: CC BY-NC 4.0, veja / see LICENSE.txt
"""

zips = [os.path.join(DIST, f"{PACK_NAME}-kit.zip")]
zipdir(KIT, zips[0], f"{PACK_NAME}-kit")
cur = os.path.join(DIST, f"{PACK_NAME}-cur")
if os.path.isdir(cur):
    write(os.path.join(cur, "LICENSE.txt"), open(os.path.join(SRC, "LICENSE.txt"), encoding="utf-8-sig").read(), "utf-8-sig")
    if ESPECTRAL:
        cur_readme = Path(SRC, "MAGIA-ESPECTRAL.txt").read_text(encoding="utf-8-sig")
    elif UNIFICADO:
        editions = ", ".join(edicao for _, _, edicao in EDICOES)
        cur_readme = CUR_README.replace(
            "Uma pasta por cor", f"Edições disponíveis: {editions}.\nDentro de cada edição, uma pasta por cor"
        ).replace("One folder per colour", f"Available editions: {editions}.\nEach edition has one folder per colour")
    else:
        cur_readme = CUR_README
    write(os.path.join(cur, "LEIA-ME.txt"), cur_readme, "utf-8-sig")
    for pack, pack_name, edicao in EDICOES:
        folder = Path(cur, edicao) if UNIFICADO else Path(cur)
        if UNIFICADO and not (folder / "hotspots-cur.json").is_file():
            raise SystemExit(f"Converta os cursores da edição {edicao} em {folder} antes de montar o ZIP .cur.")
        for cor, nome in CORES:
            if (folder / nome).is_dir():
                shutil.copy(pasta_previa(ARQ, edicao) / f"previa-{cor}.png", folder / nome / f"previa-{cor}.png")
        shutil.copy(Path(pack, "_previa.png"), Path(cur, arquivo_previa(pack_name)))
    zips.append(os.path.join(DIST, f"{PACK_NAME}-cur.zip"))
    zipdir(cur, zips[1], f"{PACK_NAME}-cur")

lines = []
for z in zips:
    h = hashlib.sha256(open(z, "rb").read()).hexdigest().upper()
    lines.append(f"{h}  {os.path.basename(z)}")
    print(f"{os.path.basename(z)}: {os.path.getsize(z) / 2**20:.1f} MB  {h}")
write(os.path.join(DIST, "SHA256.txt"), "\n".join(lines) + "\n", "ascii")
