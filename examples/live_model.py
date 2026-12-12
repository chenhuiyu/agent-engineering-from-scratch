"""Optional, explicit paid API example. No network access in core tests."""
import os
import json
import urllib.request

def main():
    key=os.environ.get("OPENAI_API_KEY")
    model=os.environ.get("OPENAI_MODEL")
    if not key or not model: raise SystemExit("Set OPENAI_API_KEY and OPENAI_MODEL; this request may incur charges.")
    body=json.dumps({"model":model,"input":"Explain cursor pagination in two sentences."}).encode()
    req=urllib.request.Request("https://api.openai.com/v1/responses",data=body,headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"},method="POST")
    with urllib.request.urlopen(req,timeout=30) as resp:
        result=json.load(resp)
    for item in result.get("output",[]):
        for content in item.get("content",[]):
            if content.get("type")=="output_text": print(content["text"])

if __name__=="__main__": main()
