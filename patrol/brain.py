"""Single-token RoboBrain route review. Only local model files are read."""
import math
from time import monotonic


def prompt(rows):
    # Give the model unambiguous units and separate the view from route metrics.
    return ("You are the route reviewer for a quadruped. This is its front camera. "
            "Select a checked route around obstacles to the same inspection station. "
            "Prefer the largest body clearance, especially near clutter. "
            "For similar clearances prefer fewer turns and shorter travel. "
            "Use X if the view conflicts with the choices.\n"
            + '\n'.join(f"{k}: clearance {round(100*m)} cm, travel {d:.2f} m, "
                        f"turn {round(math.degrees(t))} degrees, "
                        f"starts {round(abs(math.degrees(a)))} degrees {'left' if a>0 else 'right'}"
                        for k,(d,m,t,a) in zip('ABCD',rows))+
            "\nAnswer with only the best letter.")


class Brain:
    def __init__(self, path, limited=False):
        import torch
        from transformers import AutoProcessor, Qwen3VLForConditionalGeneration
        self.torch = torch
        self.proc = AutoProcessor.from_pretrained(path,local_files_only=True)
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        if limited and device == 'cuda':
            device = {'model.visual':'cuda','model.language_model.embed_tokens':'cpu',
                      'model.language_model.norm':'cpu','lm_head':'cpu',
                      'model.language_model.rotary_emb':'cpu'}
            for i in range(36):
                device[f'model.language_model.layers.{i}']='cpu'
        self.model = Qwen3VLForConditionalGeneration.from_pretrained(
            path,dtype=torch.bfloat16,device_map=device,local_files_only=True,
            attn_implementation='sdpa').eval()
        self.limited = limited
        self.device = "cpu" if limited else device

    def rank(self, image, rows):
        start = monotonic()
        chat = self.proc.apply_chat_template([dict(role='user',content=[
            dict(type='image'),dict(type='text',text=prompt(rows))])],
            tokenize=False,add_generation_prompt=True)
        inp = self.proc(text=[chat],images=[image.resize((320,192))],return_tensors='pt')
        inp = inp.to(self.device)
        letters = 'ABCD'[:len(rows)]+'X'
        ids = [self.proc.tokenizer.convert_tokens_to_ids(k) for k in letters]
        with self.torch.inference_mode():
            logits = self.model(**inp,logits_to_keep=1).logits[0,-1].float()
            probs = logits.softmax(0)[ids].tolist()
        idx = probs.index(max(probs))
        return dict(letter=letters[idx], scores=probs, seconds=round(monotonic()-start,4))


if __name__ == '__main__':
    import os, sys, json, io, base64
    from PIL import Image
    import torch
    torch.set_num_threads(min(6,int(os.getenv('NPROC','1'))))
    model = Brain(sys.argv[1], limited='--limited' in sys.argv)
    def think(image, rows):
        return model.rank(image,rows)
    if '--test' in sys.argv:
        for i in range(3):
            print(think(Image.new('RGB',(320,192),'gray'),[[6,.14,2,1],[6,.43,1,-1]]))
    else:
        think(Image.new("RGB",(320,192),"gray"),[[6,.14,2,1],[6,.43,1,-1]])
        print('ready',flush=True)
        for line in sys.stdin:
            req = json.loads(line)
            image = Image.open(io.BytesIO(base64.b64decode(req['image'])))
            reply = think(image.convert('RGB'),req['rows'])
            print(json.dumps(dict(reply,seq=req['seq']),allow_nan=False),flush=True)
