import math

def objective(r,a,eps):
    return min(r*a,max(1-eps,min(1+eps,r))*a)

def derivative(r,a,eps,h=1e-5):
    return (objective(r+h,a,eps)-objective(r-h,a,eps))/(2*h)

def experiment():
    grid=[i/10 for i in range(1,21)]
    return {"curves":[{"r":r,"positive":objective(r,1,.2),
              "negative":objective(r,-1,.2)} for r in grid],
            "slopes":{"good_far":derivative(1.5,1,.2),
                      "bad_far":derivative(.5,-1,.2),
                      "good_near":derivative(1,1,.2),
                      "bad_near":derivative(1,-1,.2)}}

def verify():
    assert math.isclose(objective(1.5,2,.2),2.4)
    assert math.isclose(objective(.5,-2,.2),-1.6)
    assert math.isclose(objective(1.5,-2,.2),-3)
    r=experiment()["slopes"]
    assert abs(r["good_far"])<1e-9 and abs(r["bad_far"])<1e-9
    assert math.isclose(r["good_near"],1,abs_tol=1e-8)
    assert math.isclose(r["bad_near"],-1,abs_tol=1e-8)

if __name__=="__main__":
    import json
    verify()
    print(json.dumps(experiment(),indent=2))
