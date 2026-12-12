"""RAG sequence/token latent-document component, not neural model reproduction."""
import math
import json

def logprob(p):
    if not 0 <= p <= 1:
        raise ValueError("invalid probability")
    return math.log(p) if p else -math.inf

def logsumexp(xs):
    xs = list(xs)
    if not xs:
        raise ValueError("empty reduction")
    m = max(xs)
    return m if m == -math.inf else m + math.log(sum(math.exp(x-m) for x in xs))

def validate(weights, probs):
    if not weights or len(weights) != len(probs) or not math.isclose(sum(weights),1):
        raise ValueError("invalid weights or rows")
    if not probs[0] or any(len(row)!=len(probs[0]) for row in probs):
        raise ValueError("invalid token dimensions")
    for p in list(weights)+[p for row in probs for p in row]:
        logprob(p)

def sequence_logprob(weights, probs):
    validate(weights,probs)
    return logsumexp(logprob(w)+sum(map(logprob,row)) for w,row in zip(weights,probs))

def token_logprob(weights, probs):
    validate(weights,probs)
    return sum(logsumexp(logprob(w)+logprob(p) for w,p in zip(weights,col)) for col in zip(*probs))

def experiment():
    w,p=[.6,.4],[[.9,.2],[.3,.8]]
    return {"sequence":math.exp(sequence_logprob(w,p)),
            "token":math.exp(token_logprob(w,p)),
            "long_sequence_logp":sequence_logprob([1],[[.01]*1000])}

def verify():
    r=experiment()
    assert math.isclose(r["sequence"],.204)
    assert math.isclose(r["token"],.2904)
    assert math.isfinite(r["long_sequence_logp"])
    assert sequence_logprob([1],[[0]]) == -math.inf
    assert token_logprob([1],[[0]]) == -math.inf
    assert math.isclose(sequence_logprob([.5,.5],[[.3],[.8]]),token_logprob([.5,.5],[[.3],[.8]]))

if __name__ == "__main__":
    verify()
    print(json.dumps(experiment(),indent=2))
