import argparse
import json
from .routes import patrol

p = argparse.ArgumentParser(description="Offline Go2 patrol on a metric grid")
p.add_argument('case', nargs='?', default='boxes',
               choices=['clear','boxes','closure','sealed','crossing'])
p.add_argument('--trace', action='store_true')
p.add_argument("--weights", help="Local RoboBrain2.5-4B model directory")
p.add_argument("--images", help="Paired forward views in decision order")
p.add_argument('--camera', help='Render MuJoCo views to a new directory')
p.add_argument('--offload', action='store_true', help='Use CPU offload for a small GPU')
args = p.parse_args()
if args.camera and args.images:
    p.error('Select either recorded views or the simulated camera')
if not args.camera and bool(args.weights) != bool(args.images):
    p.error("Provide both --weights and --images")
rank = None
if args.camera:
    from .camera import CameraReview
    rank = CameraReview(args.weights,args.camera,args.offload)
elif args.weights:
    from .review import Review
    rank = Review(args.weights, args.images)
result = patrol(args.case, rank)
if rank:
    result["reviews"] = rank.records
if not args.trace:
    result = {k:result[k] for k in ('case','arrived','pending','meters','reviews') if k in result}
print(json.dumps(result, indent=2))
