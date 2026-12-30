"""Fetches one Minecraft version from Mojang into a folder of its own, for scripts/play.ps1.

    python scripts/get_minecraft.py 26.4.1 <folder>

Every file is checked against the SHA-1 Mojang lists for it, comes from one of Mojang's own
hosts, and stays inside the folder. Files that PrismLauncher already has are copied, which
changes nothing there. Running it again only fetches what is missing.

The folder then holds libraries/, assets/ and version.json, with the class path and the
arguments play.ps1 needs in launch.json.
"""
import hashlib
import json
import os
import re
import shutil
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

MANIFEST = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
OBJECTS = "https://resources.download.minecraft.net"
HOSTS = {
    "piston-meta.mojang.com", "piston-data.mojang.com", "launchermeta.mojang.com", "launcher.mojang.com",
    "libraries.minecraft.net", "resources.download.minecraft.net",
}
PRISM = os.path.join(os.environ.get("APPDATA", ""), "PrismLauncher")


def trusted(url):
    """The address, if it is an https one of Mojang's hosts. The lists name most of them."""
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc not in HOSTS:
        raise SystemExit(f"{url} is not one of Mojang's addresses")
    return url


class Trusted(urllib.request.HTTPRedirectHandler):
    """Goes along with a redirect only when it stays with those hosts."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, trusted(newurl))


OPENER = urllib.request.build_opener(Trusted)


def inside(*names):
    """A relative path made of names from a list. Each has to be a plain file or folder name."""
    for name in names:
        if not re.fullmatch(r"[A-Za-z0-9_+][A-Za-z0-9._+-]*", name) or name.endswith("."):
            raise SystemExit(f"{'/'.join(names)} is not a path this script writes to")
    return os.path.join(*names)


def get(url):
    request = urllib.request.Request(trusted(url), headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=60) as answer:
        return answer.read()


def matches(path, sha1):
    if not os.path.isfile(path):
        return False
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha1").hexdigest() == sha1


def place(job):
    """Puts one file in place. Returns the number of bytes that had to be fetched."""
    path, url, sha1, twin = job
    if matches(path, sha1):
        return 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        os.remove(path)
    if twin and matches(twin, sha1):
        shutil.copyfile(twin, path + ".part")
        if matches(path + ".part", sha1):
            os.replace(path + ".part", path)
            return 0
    data = get(url)
    if hashlib.sha1(data).hexdigest() != sha1:
        raise SystemExit(f"{url} does not match its SHA-1")
    with open(path + ".part", "wb") as f:
        f.write(data)
    os.replace(path + ".part", path)
    return len(data)


def allowed(rules):
    """Whether Mojang's rules ask for this on 64-bit Windows, with none of the optional features."""
    verdict = not rules
    for rule in rules or ():
        system = rule.get("os", {})
        if system.get("name", "windows") == "windows" and system.get("arch", "x86_64") in ("x86_64", "amd64") \
                and "features" not in rule:
            verdict = rule["action"] == "allow"
    return verdict


def plain(arguments):
    out = []
    for a in arguments:
        if isinstance(a, str):
            out.append(a)
        elif allowed(a["rules"]):
            out += [a["value"]] if isinstance(a["value"], str) else a["value"]
    return out


def main(version, folder):
    folder = os.path.abspath(folder)
    listed = {v["id"]: v for v in json.loads(get(MANIFEST))["versions"]}
    if version not in listed:
        raise SystemExit(f"Mojang lists no Minecraft {version}")
    entry = listed[version]
    raw = get(entry["url"])
    if hashlib.sha1(raw).hexdigest() != entry["sha1"]:
        raise SystemExit("the version file does not match its SHA-1")
    meta = json.loads(raw)

    jobs, class_path = [], []
    for lib in meta["libraries"]:
        artifact = lib.get("downloads", {}).get("artifact")
        if not artifact or not allowed(lib.get("rules")):
            continue
        if lib["name"].endswith((":natives-windows-x86", ":natives-windows-arm64")):
            continue
        rel = inside("libraries", *artifact["path"].split("/"))
        class_path.append(rel)
        jobs.append((os.path.join(folder, rel), artifact["url"], artifact["sha1"], os.path.join(PRISM, rel)))
    client = meta["downloads"]["client"]
    rel = inside("libraries", "com", "mojang", "minecraft", version, f"minecraft-{version}-client.jar")
    class_path.append(rel)
    jobs.append((os.path.join(folder, rel), client["url"], client["sha1"], os.path.join(PRISM, rel)))

    index = meta["assetIndex"]
    index_path = os.path.join(folder, inside("assets", "indexes", index["id"] + ".json"))
    fetched = place((index_path, index["url"], index["sha1"], None))
    with open(index_path, encoding="utf-8") as f:
        objects = json.load(f)["objects"]
    for sha1 in {o["hash"] for o in objects.values()}:
        rel = inside("assets", "objects", sha1[:2], sha1)
        jobs.append((os.path.join(folder, rel), f"{OBJECTS}/{sha1[:2]}/{sha1}", sha1, os.path.join(PRISM, rel)))

    with ThreadPoolExecutor(16) as pool:
        fetched += sum(pool.map(place, jobs))
    with open(os.path.join(folder, "version.json"), "wb") as f:
        f.write(raw)
    with open(os.path.join(folder, "launch.json"), "w", encoding="utf-8") as f:
        json.dump({
            "version": version, "java": meta["javaVersion"]["majorVersion"], "main": meta["mainClass"],
            "assetIndex": index["id"], "classPath": class_path,
            "jvm": plain(meta["arguments"]["jvm"]), "game": plain(meta["arguments"]["game"]),
        }, f, indent=1)
    print(f"Minecraft {version}: {len(jobs)} files in {folder}, {fetched / 1e6:.0f} MB fetched")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
