class Service:
    def __init__(self):
        self.receipts={}
        self.effects=0
    def execute(self,key):
        if key not in self.receipts:
            self.effects+=1
            self.receipts[key]=self.effects
        return self.receipts[key]

def trial(crash_point,policy):
    service=Service()
    checkpoint={"intent":"k","done":False}
    if crash_point in ("after_effect","after_ack"):
        service.execute("k")
    if crash_point=="after_ack":checkpoint["done"]=True
    # Simulated restart retains service and checkpoint.
    if not checkpoint["done"]:
        key="k-retry" if policy=="new_key" else checkpoint["intent"]
        receipt=service.execute(key)
        checkpoint["done"]=True
    return {"effect_count":service.effects,"done":checkpoint["done"]}

def experiment():
    return {policy:{point:trial(point,policy) for point in
            ("before_effect","after_effect","after_ack")}
            for policy in ("new_key","same_key")}

def verify():
    r=experiment()
    assert r["new_key"]["after_effect"]["effect_count"]==2
    assert all(x["effect_count"]==1 and x["done"] for x in r["same_key"].values())

if __name__=="__main__":
    import json
    verify()
    print(json.dumps(experiment(),indent=2))
