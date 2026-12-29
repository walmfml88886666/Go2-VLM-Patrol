import argparse
import json
from .routes import patrol

p = argparse.ArgumentParser(description="Offline Go2 patrol on a metric grid")
p.add_argument('case', nargs='?', default='boxes',
               choices=['clear','boxes','closure','sealed','crossing'])
p.add_argument('--trace', action='store_true')
args = p.parse_args()
result = patrol(args.case)
if not args.trace:
    result = {k:result[k] for k in ('case','arrived','pending','meters')}
print(json.dumps(result, indent=2))
