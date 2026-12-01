import json
from pathlib import Path
from main import evaluate

sample=json.loads(Path(__file__).with_name("样例数据.json").read_text(encoding="utf-8"))

result=evaluate(sample)
assert [row["id"] for row in result["assets"]["PC-A"]]==["A1","A2"]
assert result["assets"]["PC-B"]==[{"id":"A3","source":"flow"}]
assert result["assets"]["PC-C"]==[{"id":"A4","source":"host"}]
assert result["pending"]==[{"id":"A5","reason":"binding_conflict"},{"id":"A6","reason":"no_binding"}]
print("PASS: historic address reuse, lease boundary, isolated zones, and two unresolved cases")
