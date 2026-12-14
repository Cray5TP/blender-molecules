"""Collect the measured JSON files into data.js for the HTML figures. Run before render.py."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2] / "analysis"
load = lambda n: json.loads((ROOT / n).read_text())
data = {"build": load("build-5.3.0.json"), "build524": load("build-5.2.4.json"), "bonds": load("bonds.json"),
        "render": load("render-5.3.0.json"), "render524": load("render-5.2.4.json")}
(pathlib.Path(__file__).parent / "data.js").write_text("const D = " + json.dumps(data) + ";\n")
print("wrote data.js")
