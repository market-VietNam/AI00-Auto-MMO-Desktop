import csv
import json
import argparse
from datetime import datetime, timezone
from pathlib import Path
from ai00.affiliate_mvp import research_batch

def load_products(path):
    with Path(path).open(encoding="utf-8-sig",newline="") as stream:
        reader=csv.DictReader(stream)
        required={"name","source","observed_at","price_vnd"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("missing required CSV columns")
        rows=[]
        for row in reader:
            if len(rows)>=1000:
                raise ValueError("maximum 1000 products")
            price=row["price_vnd"].strip()
            rows.append({"name":row["name"],"source":row["source"],
                         "observed_at":row["observed_at"],
                         "price_vnd":int(price) if price else None})
        return rows

def run(source, destination, now):
    results=research_batch(load_products(source),now)
    with Path(destination).open("x",encoding="utf-8") as stream:
        json.dump(results,stream,ensure_ascii=False,indent=2)
    return results

def main():
    parser=argparse.ArgumentParser(description="Import authorized product evidence; manual review only")
    parser.add_argument("source")
    parser.add_argument("destination")
    args=parser.parse_args()
    run(args.source,args.destination,datetime.now(timezone.utc))

if __name__=="__main__":
    main()
