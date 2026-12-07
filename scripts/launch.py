"""Run scripts/run.py once under a gzip receipt kept next to its output. Arguments pass through to run.py."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The toolkit sits two levels above the package; PRT_TOOLKIT overrides it on another machine.
sys.path.insert(0, os.environ.get("PRT_TOOLKIT") or os.path.normpath(os.path.join(PKG, "..", "..", "toolkit")))
from prt import integrity  # noqa: E402

args = sys.argv[1:]
out = args[args.index("--out") + 1]
os.makedirs(os.path.join(PKG, out), exist_ok=True)
env = {"PATH": "/usr/bin:/bin", "PYTHONHASHSEED": "0"}
env.update({k: os.environ[k] for k in ("MOVINGAI_DAO_DIR", "PRT_TOOLKIT") if k in os.environ})
cmd = [sys.executable, os.path.join(PKG, "scripts/run.py"), *args]
r = integrity.run_with_receipt(cmd, os.path.join(PKG, out, "receipt.json.gz"), cwd=PKG, timeout=3600,
                             env=env)
print(f"returncode={r['returncode']} seconds={r['seconds']}")
sys.exit(0 if r["returncode"] == 0 else 1)
