"""Turn the captured command output (out/*.txt, produced by really running the commands) into term.js."""
import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "out"
rd = lambda n: [l.rstrip() for l in (OUT / n).read_text(encoding="utf-8").splitlines() if l.strip()]
term = [
    {"cmd": "python -m pytest tests -q", "out": rd("pytest.txt")},
    {"cmd": "blender -b --factory-startup --python selftest.py", "out": rd("selftest-5.3.0.txt")},
    {"cmd": "blender -b --factory-startup -P examples/render_demos.py -- --out out", "out": rd("demos-5.3.0.txt")},
]
(pathlib.Path(__file__).parent / "term.js").write_text("const TERM = " + json.dumps(term) + ";\n")
print("wrote term.js", sum(len(t["out"]) for t in term), "output lines")
