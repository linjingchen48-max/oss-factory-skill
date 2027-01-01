"""Check portable skill layout and content. Does not launch a host agent."""
from pathlib import Path
import hashlib
import re

root = Path(__file__).resolve().parents[1]
source = (root / "SKILL.md").read_text(encoding="utf-8")
header = source.split("---", 2)[1]
assert re.search(r"^name: oss-factory$", header, re.M)
assert re.search(r"^description: .{30,}$", header, re.M)
manifest = {}
for line in (root / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
    digest, name = line.split("  ", 1)
    assert name not in manifest
    file = (root / name).resolve()
    assert root in file.parents and file.is_file(), name
    assert hashlib.sha256(file.read_bytes()).hexdigest() == digest, name
    manifest[name] = digest
for required in ["SKILL.md", "README.md", "agents/openai.yaml", "INSTALL.md", "LICENSE"]:
    assert required in manifest
for name in manifest:
    if not name.endswith(".md"):
        continue
    for target in re.findall(r"\]\(([^) ]+)\)", (root / name).read_text(encoding="utf-8")):
        link = target.split("#", 1)[0]
        if link and ":" not in link:
            assert (root / name).parent.joinpath(link).is_file(), target
print("Verified", len(manifest), "files and local Markdown links.")
