"""Point valid_unseen_134.csv at the ALFWorld data on this machine. Run once after downloading the data."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.abspath(os.environ.get("ALFWORLD_DATA", os.path.join(ROOT, "alfdata")))
f = os.path.join(ROOT, "valid_unseen_134.csv")
t = open(f, encoding="utf-8-sig", newline="").read()
t = re.sub(r"(?<=,)[^,\r\n]*(?=/json_2\.1\.1/valid_unseen/)", lambda m: DATA, t)
open(f, "w", encoding="utf-8-sig", newline="").write(t)
first = t.splitlines()[1].split(",")[-1]
print("OK" if os.path.isdir(first) else "NOT FOUND", first)
