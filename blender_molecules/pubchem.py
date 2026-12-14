"""Fetch a 3D SDF from PubChem (PUG REST). PubChem data is public domain; see CREDITS.md."""
import os
import time
import urllib.parse
import urllib.request


def default_cache():
    return os.environ.get("BLENDER_MOLECULES_CACHE") or os.path.join(os.path.expanduser("~"), ".cache", "blender-molecules")


def fetch(name_or_cid, cache_dir=None):
    """3D SDF for a compound name or CID, cached on disk. Returns the file path.
    Waits 0.25 s after a download (PubChem allows at most 5 requests per second)."""
    cache_dir = cache_dir or default_cache()
    os.makedirs(cache_dir, exist_ok=True)
    key = str(name_or_cid).strip()
    path = os.path.join(cache_dir, "".join(c if c.isalnum() else "_" for c in key.lower()) + ".sdf")
    if os.path.exists(path) and os.path.getsize(path) > 100:
        return path
    kind = "cid" if key.isdigit() else "name"
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/{kind}/{urllib.parse.quote(key)}/SDF?record_type=3d"
    req = urllib.request.Request(url, headers={"User-Agent": "blender-molecules"})
    data = urllib.request.urlopen(req, timeout=30).read()
    if b"V2000" not in data[:400]:
        raise ValueError(f"PubChem returned no 3D V2000 record for {key!r}")
    with open(path, "wb") as f:
        f.write(data)
    time.sleep(0.25)
    return path
