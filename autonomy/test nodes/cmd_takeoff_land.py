import asyncio
from mavsdk import System


async def main():
    # 1. Connect to PX4 SITL
    # PX4 SITL usually listens on udp://:14540 for GCS/MAVSDK
    # QGC can share this port; MAVLink supports multiple clients.
    drone = System()
    await drone.connect(system_address="udp://:14540")

    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
            if state.is_connected:
                print("Connected to drone.")
                break

    # 2. Wait for global and local position
    print("Waiting for GPS / home position (simulated)...")
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("Global position and home position OK")
            break

    # 3. Set offboard / failsafe params not needed for basic takeoff/land

    # 4. Arm
    print("Arming...")
    await drone.action.arm()

    # 5. Takeoff
    print("Taking off...")
    await drone.action.takeoff()

    # Wait some seconds to climb
    await asyncio.sleep(10)

    # 6. Land
    print("Landing...")
    await drone.action.land()

    # Wait for disarm
    while True:
        async for in_air in drone.telemetry.in_air():
            if not in_air:
                print("Landed and disarmed.")
                return
            break
        await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())

