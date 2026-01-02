# Autonomous Drone Simulation Stack

A modular autonomous‑drone simulation environment integrating PX4 SITL, NVIDIA Isaac Sim 5.x, the Pegasus PX4 backend, and QGroundControl.  
This project provides a stable, reproducible pipeline for multirotor simulation, MAVLink communication, and future autonomy development.

## Current Capabilities
- Fully working PX4 SITL (none_iris)
- Isaac Sim vehicle integration via Pegasus
- QGroundControl telemetry, arming, and mode control
- Stable MAVLink communication over UDP
- Camera intentionally disabled for stability
- Obstacle‑spawning extension under development

## Purpose
This repository serves as the foundation for future autonomy features such as find the shortest path through obstacles and sensor‑driven decision making.
