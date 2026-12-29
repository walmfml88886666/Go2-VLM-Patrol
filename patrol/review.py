"""Apply a local visual preference at a stationary planning boundary."""
import json
from pathlib import Path
from time import monotonic
from .gate import choose


class Review:
    def __init__(self, model, images):
        self.model = model
        self.images = Path(images)
        self.seq = 0
        self.records = []

    def __call__(self, rows):
        self.seq += 1
        try:
            from PIL import Image
            from .brain import Brain
            with Image.open(self.images / f'{self.seq:03d}.jpg') as file:
                image = file.convert('RGB')
            if isinstance(self.model, str):
                self.model = Brain(self.model,limited=getattr(self,'limited',False))
                self.model.rank(Image.new("RGB",(320,192),"gray"),[[6,.14,2,1],[6,.43,1,-1]])
            start = monotonic()
            reply = self.model.rank(image, rows)
            reply['seq'] = self.seq
            elapsed = monotonic() - start
            i, status = choose(rows, 0, reply, self.seq, elapsed)
        except (ImportError, RuntimeError, ValueError, TypeError, OSError, KeyError):
            i, status, reply, elapsed = 0, 'unavailable', None, None
        self.records.append(dict(rows=rows, selected=i, status=status, reply=reply,
                                 elapsed=elapsed))
        return i, status
