import math
import pickle
import re
from collections import Counter
from pathlib import Path

MODEL = Path(__file__).with_name('Moled.pkl')

class Summarizer:
    def __init__(self):
        self.stop = set("""a an the is am are were was been be being do does did have has had
        he she we they it its his her their you your i my our us this these those that
        and but or so if then than as for with from in into on at by to of up out
        will would can could should may might must which who what when where how why
        also about there here all some more very such other over through between each""".split())
        self.diversity = .7

    def predict(self, text, count=5):
        sentences = list(dict.fromkeys(s.strip() for s in
            re.split(r'(?<=[.!?])\s+|\n\s*\n', text) if s.strip()))
        terms = [set(re.findall(r"\b\w+\b", s.lower())) - self.stop for s in sentences]
        freq = Counter(t for group in terms for t in group)
        scores = [sum(math.log1p(freq[t]) for t in group) / max(1,len(group))**.65
                  for group in terms]
        remaining = {i for i,g in enumerate(terms) if g}
        selected = []
        while remaining and len(selected) < count:
            best = max(remaining, key=lambda i:(scores[i],-i))
            selected.append(best)
            remaining.remove(best)
            for i in list(remaining):
                overlap = len(terms[i] & terms[best]) / len(terms[i] | terms[best])
                if overlap >= .8:
                    remaining.remove(i)
                else:
                    scores[i] *= 1 - self.diversity * overlap
        return [sentences[i] for i in sorted(selected)]

if __name__ == '__main__':
    import summarizer
    MODEL.write_bytes(pickle.dumps(summarizer.Summarizer(), protocol=4))
