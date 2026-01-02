import asyncio
from mavsdk import System
from mavsdk.offboard import OffboardError, VelocityNedYaw


async def connect_drone():
    drone = System()
    await drone.connect(system_address="udp://:14540")

    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
            if state.is_connected:
                print("Connected to drone.")
                break

    print("Waiting for global and home position OK...")
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("Global and home position OK")
            break

    return drone


async def arm_and_takeoff(drone, takeoff_alt=-5.0):
    # NED: z is down, so negative altitude for "up"
    print("Arming...")
    await drone.action.arm()

    print("Taking off (using action.takeoff)...")
    await drone.action.takeoff()
    await asyncio.sleep(8)

    # Optionally adjust altitude via offboard later
    print("Takeoff complete.")


async def start_offboard(drone):
    print("Starting offboard mode...")
    # First send a neutral setpoint
    await drone.offboard.set_velocity_ned(
        VelocityNedYaw(north_m_s=0.0, east_m_s=0.0, down_m_s=0.0, yaw_deg=0.0)
    )
    try:
        await drone.offboard.start()
        print("Offboard started.")
    except OffboardError as error:
        print(f"Offboard start failed: {error._result}")
        print("Disarming...")
        await drone.action.disarm()
        return False
    return True


async def goto_relative_ned(drone, north, east, down, speed=1.0):
    """
    Simple P-like controller in NED frame.
    north, east, down: desired offset (meters) relative to starting point.
    speed: nominal speed (m/s).
    """
    print(f"Going to relative NED: N={north}, E={east}, D={down} (m)")

    # Get initial position (home reference)
    async for pos in drone.telemetry.position_velocity_ned():
        start_n = pos.position.north_m
        start_e = pos.position.east_m
        start_d = pos.position.down_m
        break

    target_n = start_n + north
    target_e = start_e + east
    target_d = start_d + down

    def compute_cmd(curr, target, k=0.5, max_speed=speed):
        err = target - curr
        v = k * err
        if v > max_speed:
            v = max_speed
        if v < -max_speed:
            v = -max_speed
        return v, abs(err)

    while True:
        async for pos in drone.telemetry.position_velocity_ned():
            curr_n = pos.position.north_m
            curr_e = pos.position.east_m
            curr_d = pos.position.down_m
            break

        vn, err_n = compute_cmd(curr_n, target_n)
        ve, err_e = compute_cmd(curr_e, target_e)
        vd, err_d = compute_cmd(curr_d, target_d)

        await drone.offboard.set_velocity_ned(
            VelocityNedYaw(
                north_m_s=vn,
                east_m_s=ve,
                down_m_s=vd,
                yaw_deg=0.0,
            )
        )

        # Stop condition: all axis errors < threshold
        if err_n < 0.2 and err_e < 0.2 and err_d < 0.3:
            print("Reached target (within tolerance).")
            break

        await asyncio.sleep(0.1)


async def main():
    drone = await connect_drone()
    await arm_and_takeoff(drone)

    if not await start_offboard(drone):
        return

    # Example: move 10 m north, 5 m east, and keep similar altitude
    await goto_relative_ned(drone, north=10.0, east=5.0, down=0.0, speed=1.5)

    # Stop offboard and land
    print("Stopping offboard...")
    try:
        await drone.offboard.stop()
    except OffboardError as error:
        print(f"Offboard stop failed: {error._result}")

    print("Landing...")
    await drone.action.land()
    await asyncio.sleep(10)
    print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
