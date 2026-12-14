Divine Prisma: prismatic cursors for Guild Wars 2
===============================================

Original cursors by the DIVINE guild. Each edition has 20 designs in seven
colours, with Normal and White outline variants at 32, 48, 64, 96 and 128 px.
Find the edition previews at the top of the kit or inside _arquivos\previas.

Some file names are in Portuguese: "Instalar" = install, "Desinstalar" =
uninstall, "previa" = preview, "brilho" = glow, "manual (sem script)" =
manual (no script). On a non-Portuguese Windows the installer window is in
English.


WINDOWS INSTALLATION
--------------------
1. Install Nexus (https://raidcore.gg/Nexus). In game, open Ctrl+O >
   Addons > Library > Custom Cursors > Install. Close the game.
2. Right-click the ZIP and select Extract All. Use a new folder.
   Keep Instalar.bat next to the _arquivos folder.
3. Run Instalar.bat. Check the game folder. If needed, click Browse
   and select the folder containing Gw2-64.exe.
4. Choose an edition, colour, appearance and size. Compare 48 px and
   64 px on both backgrounds. Click Install cursors.
5. Wait for confirmation and launch the game. To change your selection,
   close the game and repeat steps 3 and 4.

If installation fails, open the details panel. The installer backs up
an existing settings.json before updating it.


WHICH SIZE?
-----------
48 px is the default. On a large screen or with a bigger game UI, try 64 px.
96 and 128 px are for a really big cursor. The window shows the preview at
actual size.

The game has three "Cursor contrast" modes (Options > General >
Accessibility): Off, Low and High. Your appearance and size apply to all
recognised cursors across these modes. In High mode only the default arrow
is mapped (see NOTES).


WHAT THE INSTALLER CHANGES
--------------------------
- Only the game cursors we know about: arrow, talk, interact, hands, revive,
  crosshair, inspect (magnifier), salvage kit and resize.
- The enemy arrow stays red. The ally arrow (the one over friendly NPCs)
  uses your colour. If you'd rather keep the game's green, turn on "Ally
  arrow in green" in the window.
- Other cursors and other addon options are left alone.
- It backs up settings.json before changing it
  (settings.json.backup-divine-prisma-...).

The game doesn't use some of the drawings: hammer, rotate,
target, area target and pointing hand. They go into the pack folder as
extras; to use one, pick it in the Custom Cursors menu in game.
There is no hammer cursor in the game. Salvage kits (infinite ones too) use
the arrow with green or red circular arrows, and the installer already
replaces that one.


UNINSTALL
---------
Open Instalar.bat and click Uninstall to restore the game cursors. The window
lets you keep or delete the edition folders. Desinstalar.bat runs the
command-line uninstaller.


WHERE THINGS ARE
----------------
Custom Cursors lives INSIDE your game folder (the one with Gw2-64.exe), and
that folder differs from PC to PC. For example: C:\Program Files\Guild Wars 2,
D:\Games\Guild Wars 2, or on Steam ...\steamapps\common\Guild Wars 2.

  <game folder>\addons\CustomCursors\settings.json         settings
  <game folder>\addons\CustomCursors\cursors\divine-prisma\  Classic
  <game folder>\addons\CustomCursors\cursors\divine-prisma-magia-espectral\  Spectral Magic
  <game folder>\addons\CustomCursors\cursors\divine-prisma-bronze-esmaltado\  Enamelled Bronze
  <game folder>\addons\CustomCursors\cursors\divine-prisma-orquidea\  Orchid
  <game folder>\addons\CustomCursors\cursors\divine-prisma-celestial\  Celestial
  <game folder>\addons\CustomCursors\cursors\divine-prisma-eclipse-celestial\  Celestial Eclipse
  <game folder>\addons\CustomCursors\cursors\divine-prisma-lotus-ancestral\  Ancestral Lotus

Installing Classic updates compatible file paths from the old gw2-facetado
edition to the current one.

If the window can't find the game folder, click "Browse...". Not sure where
it is? Right-click the Guild Wars 2 shortcut > "Open file location". On
Steam: right-click the game > Manage > Browse local files.


IS IT SAFE?
-----------
- There is no .exe. The .bat files run the PowerShell scripts in
  _arquivos\instalador. You can open them in Notepad and read them first.
- The scripts don't use the internet, don't ask for admin rights, and only
  touch:
    addons\CustomCursors\settings.json   (backed up)
    addons\CustomCursors\cursors\divine-prisma\
    addons\CustomCursors\cursors\divine-prisma-magia-espectral\
    addons\CustomCursors\cursors\divine-prisma-bronze-esmaltado\
    addons\CustomCursors\cursors\divine-prisma-orquidea\
    addons\CustomCursors\cursors\divine-prisma-celestial\
    addons\CustomCursors\cursors\divine-prisma-eclipse-celestial\
    addons\CustomCursors\cursors\divine-prisma-lotus-ancestral\
- The .bat uses "-ExecutionPolicy Bypass" because Windows blocks scripts
  downloaded from the internet. It only applies to this script, this once.
- Compare the ZIP's SHA-256 with the one on the download page:
    certutil -hashfile divine-prisma-kit.zip SHA256


NO SCRIPT (MANUAL INSTALL)
--------------------------
1. Copy the chosen edition's folder from _arquivos into
   <game folder>\addons\CustomCursors\cursors\
2. Select the edition, appearance, colour and size under
   _arquivos\manual (sem script), then copy settings.json into
   <game folder>\addons\CustomCursors\
   WARNING: this replaces the whole settings.json. If you already had
   cursors set up in the addon, keep a copy of yours first.
You can also pick each cursor in the Custom Cursors menu in game. The click
point of every file is in the edition's hotspots.json under _arquivos.


NOTES
-----
- High cursor contrast: in that mode the game uses another set of cursors,
  and so far only the default arrow has been identified. The others show the
  game default. If you play in High mode, please say so on the project page.
- Custom Cursors may log a warning when not every game cursor has a file set
  (addon issue #4). It's only a warning.
- Addons are third-party. ArenaNet doesn't review or approve any of them,
  and you use them at your own risk. This pack only changes how the cursor
  looks.
- Not affiliated with ArenaNet, NCSOFT or the author of Custom Cursors.


PROJECT AND LICENSE
-------------------
Page, source code and issues: https://github.com/divinegw/divine-prisma
Artwork: CC BY-NC 4.0 (share and modify with credit, no commercial use).
Scripts: MIT.
