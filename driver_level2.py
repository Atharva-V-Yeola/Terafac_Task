#!/usr/bin/env python3
"""
Level-2: moving obstacles
"""
import requests
import time

GOAL_CORNERS = {"NE": (45, -45), "NW": (-45, -45),
                "SE": (45, 45),  "SW": (-45, 45)}
MAX_MOVES = 50
MOVE_STEP = 5
TURN_STEP = 30
SLEEP = 0.4

def set_goal(corner):
    x, z = GOAL_CORNERS[corner]
    requests.post("http://localhost:5000/goal", json={"x": x, "z": z})

def reset_all():
    requests.post("http://localhost:5000/reset")

def get_collisions():
    return requests.get("http://localhost:5000/collisions").json()["count"]

def move_fwd(dist=MOVE_STEP):
    requests.post("http://localhost:5000/move_rel",
                  json={"turn": 0, "distance": dist})

def turn(angle=TURN_STEP):
    requests.post("http://localhost:5000/move_rel",
                  json={"turn": angle, "distance": 0})

def enable_moving_obs():
    cfg = {"enabled": True, "speed": 0.05,
           "bounds": {"minX": -45, "maxX": 45, "minZ": -45, "maxZ": 45},
           "bounce": True}
    requests.post("http://localhost:5000/obstacles/motion", json=cfg)

def run_once(corner):
    set_goal(corner)
    reset_all()
    enable_moving_obs()
    collisions = 0
    for _ in range(MAX_MOVES):
        move_fwd()
        time.sleep(SLEEP)
        new = get_collisions()
        if new > collisions:
            collisions = new
            print("💥 Collision!")
            turn()
            time.sleep(SLEEP)
    print(f"🏁 {corner}: {collisions} collisions (moving)")
    return collisions

if __name__ == "__main__":
    summary = {}
    for c in ["NE", "NW", "SE", "SW"]:
        print("---", c, "moving ---")
        summary[c] = run_once(c)
    print("===== L2 SUMMARY =====")
    for k, v in summary.items():
        print(k, ":", v)
    avg = sum(summary.values()) / 4
    print("Average collisions:", avg)