#!/usr/bin/env python3
"""
Level-1: static obstacles only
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

def run_once(corner):
    set_goal(corner)
    reset_all()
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
    print(f"🏁 {corner}: {collisions} collisions (static)")
    return collisions

if __name__ == "__main__":
    summary = {}
    for c in ["NE", "NW", "SE", "SW"]:
        print("---", c, "static ---")
        summary[c] = run_once(c)
    print("===== L1 SUMMARY =====")
    for k, v in summary.items():
        print(k, ":", v)
    avg = sum(summary.values()) / 4
    print("Average collisions:", avg)