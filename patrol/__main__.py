import argparse
import json
from .routes import patrol

p = argparse.ArgumentParser(description="Offline Go2 patrol on a metric grid")
p.add_argument('case', nargs='?', default='boxes',
               choices=['clear','boxes','closure','sealed','crossing'])
p.add_argument('--trace', action='store_true')
p.add_argument("--weights", help="Local RoboBrain2.5-4B model directory")
p.add_argument("--images", help="Paired forward views in decision order")
args = p.parse_args()
if bool(args.weights) != bool(args.images):
    p.error("Provide both --weights and --images")
rank = None
if args.weights:
    from .review import Review
    rank = Review(args.weights, args.images)
result = patrol(args.case, rank)
if rank:
    result["reviews"] = rank.records
if not args.trace:
    result = {k:result[k] for k in ('case','arrived','pending','meters','reviews') if k in result}
print(json.dumps(result, indent=2))
