"""Small, offline Python onboarding exercises. Run: python -m textbook.zero"""
import json

def greeting(name):
    if not isinstance(name,str) or not name.strip():
        raise ValueError("name must be nonempty text")
    return "Hello, "+name.strip()

def count_roles(messages):
    counts={}
    for message in messages:
        role=message["role"]
        counts[role]=counts.get(role,0)+1
    return counts

def safe_message(raw):
    def pairs(items):
        out={}
        for key,value in items:
            if key in out:
                raise ValueError("duplicate key")
            out[key]=value
        return out
    if not isinstance(raw,str) or len(raw.encode("utf-8"))>4096:
        raise ValueError("invalid input size")
    data=json.loads(raw,object_pairs_hook=pairs)
    if type(data) is not dict or set(data)!={"role","content"}:
        raise ValueError("invalid fields")
    if data["role"]!="user" or not isinstance(data["content"],str) or not data["content"].strip():
        raise ValueError("invalid role or content")
    return {"role":"user","content":data["content"].strip()}

if __name__=="__main__":
    print(greeting("Ada"))
    messages=[safe_message('{"role":"user","content":" hello "}')]*2
    print(count_roles(messages))
