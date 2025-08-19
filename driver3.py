#!/usr/bin/env python3
"""
Level-3: speed vs collisions
- runs the same corner 5 times at 5 obstacle speeds
- auto-plots bar chart
"""
import requests
import time
import numpy as np
import matplotlib.pyplot as plt

CORNER = "NE"          # one corner is enough
GOAL = (45, -45)
MAX_MOVES = 50
MOVE_STEP = 5
TURN_STEP = 30
SLEEP = 0.4
GOAL_RADIUS = 12
SPEEDS = [0.02, 0.04, 0.06, 0.08, 0.10]

def set_goal():
    requests.post("http://localhost:5000/goal", json={"x": GOAL[0], "z": GOAL[1]})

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

def enable_moving_obs(speed=0.05):
    cfg = {"enabled": True, "speed": speed,
           "bounds": {"minX": -45, "maxX": 45, "minZ": -45, "maxZ": 45},
           "bounce": True}
    requests.post("http://localhost:5000/obstacles/motion", json=cfg)

def run_once(speed):
    set_goal()
    reset_all()
    enable_moving_obs(speed)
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
    print(f"Speed {speed}: {collisions} collisions")
    return collisions

if __name__ == "__main__":
    print("Running NE corner at five speeds …")
    data = []
    for s in SPEEDS:
        print("--- speed", s, "---")
        data.append(run_once(s))
        time.sleep(2)

    # plot
    plt.figure(figsize=(6, 4))
    plt.bar(SPEEDS, data, color='steelblue')
    plt.xlabel("Obstacle speed")
    plt.ylabel("Collisions to reach goal")
    plt.title("Level-3: Obstacle Speed vs Average Collisions")
    plt.tight_layout()
    plt.savefig("level3_graph.png")
    plt.show()

    print("Graph saved: level3_graph.png")