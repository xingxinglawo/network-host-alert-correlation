"""Attribute supplied SOC alerts using mock historical asset leases."""
from collections import defaultdict
from datetime import datetime

def stamped(value):
    moment=datetime.fromisoformat(value)
    if moment.utcoffset() is None:
        raise ValueError("Time offset is required")
    return moment

def evaluate(data):
    by_location=defaultdict(list)
    for lease in data["leases"]:
        start,end=stamped(lease["start"]),stamped(lease["end"])
        if start>=end:
            raise ValueError("Lease interval is empty")
        by_location[lease["zone"],lease["address"]].append((start,end,lease["asset"]))

    mapped=defaultdict(list)
    pending=[]
    seen=set()
    for event in data["alerts"]:
        if event["id"] in seen:
            raise ValueError("Duplicate alert identifier")
        seen.add(event["id"])
        at=stamped(event["at"])
        leases=by_location.get((event["zone"],event["address"]),[])
        assets={asset for start,end,asset in leases if start<=at<end}
        if len(assets)!=1:
            pending.append({"id":event["id"],"reason":"binding_conflict" if assets else "no_binding"})
            continue
        mapped[assets.pop()].append({"id":event["id"],"source":event["source"]})
    return {"assets":dict(sorted(mapped.items())),"pending":pending}

if __name__=="__main__":
    import argparse
    import json
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample",nargs="?",type=Path,default=Path(__file__).with_name("样例数据.json"))
    data=json.loads(parser.parse_args().sample.read_text(encoding="utf-8"))
    print(json.dumps(evaluate(data),ensure_ascii=False,indent=2))
