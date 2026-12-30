"""One stationary comparison at most, retaining the original candidate indices."""
from pathlib import Path
from time import monotonic

from .focus import shortlist
from .gate import choose


class Review:
    def __init__(self, model, images):
        self.model = model
        self.images = Path(images)
        self.seq = 0
        self.records = []

    def skip(self, rows):
        # Paired images are numbered by decision, including a skipped comparison.
        self.seq += 1
        self.records.append(dict(rows=rows, keep=[0], selected=0, status='geometry'))
        return 0, 'geometry'

    def __call__(self, rows):
        keep = shortlist(rows)
        if len(keep) == 1:
            return self.skip(rows)
        choices = [rows[k] for k in keep]
        self.seq += 1
        try:
            from PIL import Image
            from .brain import Brain
            with Image.open(self.images / f'{self.seq:03d}.jpg') as file:
                image = file.convert('RGB')
            if isinstance(self.model, str):
                model = Brain(self.model, limited=getattr(self, 'limited', False))
                model.rank(Image.new("RGB", (320, 192), "gray"), [[6,.14,2,1],[6,.43,1,-1]])
                self.model = model
            start = monotonic()
            reply = self.model.rank(image, choices)
            elapsed = monotonic() - start
            if isinstance(reply, dict):
                reply = dict(reply, seq=self.seq)
            j, status = choose(choices, 0, reply, self.seq, elapsed)
            i = keep[j]
            if status == 'invalid':
                reply = None
        except (ImportError, RuntimeError, ValueError, TypeError, OSError, KeyError):
            i, status, reply, elapsed = 0, 'unavailable', None, None
        self.records.append(dict(rows=rows, keep=keep, selected=i, status=status,
                                 reply=reply, elapsed=elapsed))
        return i, status
