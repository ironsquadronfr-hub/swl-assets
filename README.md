# swl-assets — the asset store for the Iron Squadron work on the SWL TTS mod

Every file Tabletop Simulator downloads at runtime for our additions to the
Star Wars Legion mod lives here, and nowhere else. This repository holds no
code and takes no pull requests against its contents: its only job is to be
a stable address.

Serve a file from the `main` branch, raw:

```
https://raw.githubusercontent.com/ironsquadronfr-hub/swl-assets/main/assets/<file>
```

## The three rules

**1. Never delete a file.** A URL that has ever been live is referenced by
saves we cannot see — a playtester's table from three weeks ago, someone's
copy of the mod. A few hundred megabytes cost nothing; a save that no
longer loads costs a player. Files that nothing in the current code
references stay anyway, and the manifest marks them.

**2. Never rename a file; replace it in place, with `tools/replace.py`.**
A new version of a file keeps its name, so the folder does not grow with
every update and nothing that points at the file has to change:

```
python3 tools/replace.py <file in assets/> <new version>
```

The tool copies the new bytes over the old ones and updates the file's line
in `MANIFEST.csv`: sha256, size, and the `remplace` column (the date of the
last replacement). It refuses a file of another kind, an image whose size
changes (unless `--resize`), and identical bytes.

Why the `remplace` column matters: TTS caches by URL and never asks again,
so a file changed in place would reach everyone who already has it as the
*old* file, forever. The mod's beta release therefore loads every replaced
file as `<file>?v=<first 8 characters of its sha256>` — a new address for TTS,
the same file for GitHub. `loader/build_release.py --store-manifest` adds that
version everywhere the mod names the file, and
`loader/check_release_assets.py` refuses a release that misses one. A file
never replaced keeps its bare address, so nobody downloads it again.

What this does not cover: a copy of the mod that names our files without going
through that release step — halestom's stable, an old save. There a replaced
file shows as the old one to a player who has it cached, and as the new one to
a player who does not, until the change reaches that copy.

A lossless re-encode (decoded pixels or values proven identical to the old
file) needs no version: a stale cache shows exactly the same thing. This was
done once, on 2026-11-12, for every JPG, PNG, OBJ and JSON file; such a
re-encode updates sha256 and size by hand and leaves `remplace` empty.

**3. Every file is listed in `MANIFEST.csv`.** Name, sha256, size, the batch
it came from, and where it came from originally. A file on disk that is not
in the manifest, or a manifest line with no file, is a bug.

## The one folder with other rules: `assets/veil-backdrops/`

The pictures behind the loading veil, shown in turn, one per load. The mod
lists this folder through the GitHub API, so the folder IS the list: drop a
picture in to add it to the rotation, delete it to take it out. No code
change, no manifest line.

- **Deleting is allowed here**, and only here: a picture leaves the rotation
  when its contract or its season ends. A save still pointing at it shows
  the plain dark veil once, then moves on to the next picture.
- **Never replace a picture under the same name.** TTS caches by URL, so a
  player who has seen the old one would keep seeing it for good. A new
  picture is a new name.
- 16:9, 1920x1080, JPG or PNG, no text and no dark band of its own: the
  band, the logo and the shortcut sheet are drawn on top.

## Maps rebuilt by us: `assets/map/<map>/`

A map we relight and rework (baked light, rebuilt pieces, its effects as Unity
bundles) keeps all its files in its own folder, for example `assets/map/aldhani/`.
The three rules hold there as everywhere: never delete, never rename (names
carry no version number; a rebake replaces each file in place with
`tools/replace.py`), and every file is in `MANIFEST.csv`, named by its path
under `assets/` (`map/aldhani/05_battlefield.jpg`).

## What is in here

| batch | files | what it is |
|---|---:|---|
| `isq-metal-rebuilds` | 82 | Unity bundles rebuilt for Metal, the Mac rendering fix |
| `isq-overlay-assets` | 91 | range and cohesion overlays, projectors, silhouettes, the height guide |
| `isq-token-assets` | 16 | the V2 tokens, including the dual-platform smoke volume |
| `isq-map-assets` | 3 | the Imperial Checkpoint marble, recovered from the Wayback Machine, and the POI guide projector (v1, v2) |
| `flier` | 34 | the Flier rank (2026): the flying vehicle stand in plexiglass (Windows, Mac and Linux bundles, invisible collision twins), the flight rulers and their Maximum Move rings, the Flier order tokens and tray slot, the T-65 X-wing card, and the T-65 model and texture from the TTS X-Wing mod (used with permission) |
| `featured-maps` | 65 | Featured Map assets rescued off fragile third-party hosts, two that died on Steam, and Geonosis's dust rebuilt |
| `map-aldhani` | 56 | Aldhani, "Authority is Brittle" relit: baked light on the mat and every piece, the rebuilt destroyed wall, and the Eye of Aldhani (meteor sky, projector and plates; Windows, Mac and Linux bundles) |
| `map-umbara` | 59 | Umbara, "Train Wreck": a crashed hover train, two Umbaran power generators, trees and tentacles, light meshes with their own collision shapes, baked paint; volumetric fog that flows around the scenery and opens around a moved miniature (Windows, Mac and Linux), and ToMos's flame effect. The 33 POI spots were checked against the November 2026 rulebook |
| `table-trim` | 6 | the leather laid over the table's blue glass strips, picked on the computer screen (Tools, Table edges): black leather (12-inch tile) and the same leather worn by decades in a barn (one 72-inch image), each with its normal map and its bowed strip |

The `featured-maps` batch deserves a word. The ten Featured Maps pull 258
assets, and 196 of those sit on Steam's own CDN — the same host the whole
mod already depends on, so re-hosting them would buy nothing and cost 58 MB.
The other 62 sat on personal imgur accounts, one author's Dropbox,
anonymous gists, a pastebin and a texture site. Those are the ones here.
Two more joined later: the mesh and texture of Geonosis's "Destroyed
Advanced Dwarf Spider Droid", which did die on Steam. No copy survived
anywhere public; these are the original bytes, recovered from a player's TTS
cache. Their original addresses are in the manifest's `origine` column.
The last one is not a rescue but a rebuild: Geonosis's drifting dust lived on
infinitebucket.com, whose domain is gone with no copy left anywhere, so
`geonosis_dust_v1.unity3d` recreates the effect (a low dust veil and
occasional gusts that curl into a ring), Windows and Mac in one bundle.

## Checking the store is alive

```
python3 tools/audit_urls.py           # every URL answers (ranged GET, fast)
python3 tools/audit_urls.py --deep    # ...and the bytes still hash right
```

The fast pass is what belongs on a schedule. HEAD requests lie on some CDNs
— they answer 200 for files that are gone — so the audit always asks for a
byte range instead.

## Keeping the repository small

Replacing a file keeps `assets/` the same size, but git keeps every old
version in the history, and GitHub counts the history: the repository grows
by the new file at each replacement. GitHub asks for repositories under
1 GB, and insists from 5 GB on.

`tools/purge_history.sh` measures the old versions the history still holds
(replaced files, nothing else) and, with `--go`, rewrites the history without
them. It is a heavy step, run only when the repository nears the size we set
and only on the maintainer's say:

- the addresses of the current files do not change (the mod serves `main`
  by name, never a commit), but every commit's id does: every clone must be
  cloned again, and nothing may point at a commit of this repository;
- it needs `git filter-repo` (`brew install git-filter-repo`) and a force
  push of `main`, done by hand after checking the result.

## Why a repository of its own

These files used to live on `mod/data/` of the `isq-qol` branch of our fork
of the mod: a feature branch doing double duty as a CDN. That works right
up until someone renames the branch, force-pushes it, or deletes it after a
merge — and then the mod stops installing for everyone. It has happened
before to this mod, when the host the original authors used went dark and
took 803 assets with it. Those old paths are still live and will stay live;
nothing new goes there.
