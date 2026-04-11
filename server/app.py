import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import uvicorn
from fastapi import FastAPI, Body
from env import OfficeAssistantEnv

app = FastAPI()
environment = OfficeAssistantEnv()

@app.get("/")
def read_root():
    return {"status": "ok", "message": "OfficeAssistant Environment is running"}


@app.post("/reset")
def reset():
    obs_dict = environment.reset()
    return {"observation": obs_dict, "info": {}}

@app.post("/step")
def step(action: dict = Body(...)):
    # Safely convert incoming json to the OfficeAction schema before stepping
    # We pass it dynamically as keyword arguments
    from schema import OfficeAction
    act = OfficeAction(**action)
    obs_dict, reward, done, info = environment.step(act)
    return {
        "observation": obs_dict,
        "reward": reward,
        "done": done,
        "truncated": False,
        "info": info
    }

def main():
    uvicorn.run(app, host="0.0.0.0", port=7860)

if __name__ == "__main__":
    main()
