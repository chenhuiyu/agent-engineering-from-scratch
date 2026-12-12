import json
from agent import Runtime, simulated_model

if __name__ == "__main__":
    runtime=Runtime()
    for actor,question in [("alice","Where is A100?"),("alice","Where is B200?"),("bob","Where is B200?"),("alice","Where is my order?")]:
        outcome=runtime.run(actor,question,simulated_model)
        print(json.dumps({"actor":actor,"question":question,"answer":outcome.answer,"trace":outcome.trace},indent=2))
