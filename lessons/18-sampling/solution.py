import math
def distribution(logits, temperature=1):
    if not logits or not math.isfinite(temperature) or temperature <= 0 or not all(map(math.isfinite, logits)):
        raise ValueError('invalid distribution')
    m=max(logits); w=[math.exp((x-m)/temperature) for x in logits]; s=sum(w)
    return [x/s for x in w]
