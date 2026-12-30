import json
import sys

from steady_teammate.source_audit import _successful

latest = {}
for line in open(sys.argv[1], encoding="utf-8"):
    line = line.strip()
    if not line:
        continue
    record = json.loads(line)
    latest[record["key"]] = record
ok = sum(1 for record in latest.values() if _successful(record))
print(ok)
