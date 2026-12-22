import os
from time import sleep
from threading import Lock, Thread

import socketio
from dotenv import load_dotenv
from gpiozero import OutputDevice, DistanceSensor, InputDevice, Buzzer, LED, AngularServo


load_dotenv()

SERVER_URL = os.getenv("SERVER_URL")
DEVICE_TOKEN = os.getenv("DEVICE_TOKEN")
CAR_ID = os.getenv("CAR_ID")

missing_env = [
    name
    for name, value in (
        ("SERVER_URL", SERVER_URL),
        ("DEVICE_TOKEN", DEVICE_TOKEN),
        ("CAR_ID", CAR_ID),
    )
    if not value
]

if missing_env:
    raise RuntimeError(
        "Eksik ortam degiskenleri: "
        + ", ".join(missing_env)
        + ". .env dosyasini .env.example uzerinden olusturun."
    )


in1 = OutputDevice(17)
in2 = OutputDevice(27)
in3 = OutputDevice(22)
in4 = OutputDevice(23)

sonar = DistanceSensor(echo=6, trigger=5, max_distance=2.0)
rain_sensor = InputDevice(13)

horn = Buzzer(19, active_high=False)
headlights = LED(26)
wiper = AngularServo(12, min_angle=-90, max_angle=90)

wiper_speed = 0
current_drive_command = "stop"
drive_lock = Lock()

sio = socketio.Client(reconnection=True)

VALID_DRIVE_COMMANDS = {"forward", "backward", "left", "right", "stop"}
VALID_ACCESSORIES = {"horn", "headlights", "flash", "wiper"}


def stop_motors():
    in1.off()
    in2.off()
    in3.off()
    in4.off()


def set_motor_outputs(active_pins):
    for pin in (in1, in2, in3, in4):
        if pin in active_pins:
            pin.on()
        else:
            pin.off()


def execute_drive_command(command):
    global current_drive_command

    with drive_lock:
        if command == current_drive_command:
            return

        if command == "stop":
            stop_motors()
        else:
            if current_drive_command != "stop":
                stop_motors()
                sleep(0.05)

            motor_outputs = {
                "forward": (in2, in4),
                "backward": (in1, in3),
                "left": (in1, in4),
                "right": (in2, in3),
            }
            set_motor_outputs(motor_outputs[command])

        current_drive_command = command


def execute_accessory_command(accessory, state):
    global wiper_speed

    if accessory == "horn":
        if state == "on":
            horn.on()
        elif state == "off":
            horn.off()
    elif accessory == "headlights":
        if state == "on":
            headlights.on()
        elif state == "off":
            headlights.off()
    elif accessory == "flash":
        if state == "trigger":
            headlights.blink(on_time=0.1, off_time=0.1, n=3, background=True)
    elif accessory == "wiper":
        wiper_speed = state


def read_telemetry():
    return {
        "distance_cm": round(sonar.distance * 100, 1),
        "raining": not rain_sensor.is_active,
    }


def apply_safe_state():
    global current_drive_command, wiper_speed

    with drive_lock:
        stop_motors()
        current_drive_command = "stop"
    horn.off()
    wiper_speed = 0
    wiper.angle = 0


def send_command_result(command_type, command, status, message):
    sio.emit(
        "command_result",
        {
            "command_type": command_type,
            "command": command,
            "status": status,
            "message": message,
        },
    )


def reject_command(command_type, command, message):
    send_command_result(command_type, command, "rejected", message)


def telemetry_loop():
    while True:
        if sio.connected:
            sio.emit("telemetry_update", read_telemetry())
        sleep(2)


def wiper_loop():
    global wiper_speed

    while True:
        if wiper_speed == 0:
            sleep(0.2)
            continue

        delay = {1: 0.8, 2: 0.45, 3: 0.25}.get(wiper_speed, 0.8)
        wiper.angle = -90
        sleep(delay)
        wiper.angle = 90
        sleep(delay)
        wiper.angle = 0


@sio.event
def connect():
    print(f"[CONNECTED] SmartXCar server connected: {SERVER_URL}")


@sio.event
def disconnect():
    apply_safe_state()
    print("[DISCONNECTED] Safe state applied")


@sio.on("drive_command")
def on_drive_command(payload):
    if not isinstance(payload, dict):
        reject_command("drive", None, "Payload dict formatinda olmali.")
        return

    command = payload.get("command")
    if command not in VALID_DRIVE_COMMANDS:
        reject_command("drive", command, "Gecersiz surus komutu.")
        return

    execute_drive_command(command)
    send_command_result(
        "drive",
        command,
        "executed",
        "Komut Raspberry Pi üzerinde işlendi.",
    )


@sio.on("accessory_command")
def on_accessory_command(payload):
    if not isinstance(payload, dict):
        reject_command("accessory", None, "Payload dict formatinda olmali.")
        return

    accessory = payload.get("accessory")
    state = payload.get("state")

    is_wiper_state = isinstance(state, int) and not isinstance(state, bool)

    is_valid = (
        (accessory in {"horn", "headlights"} and state in {"on", "off"})
        or (accessory == "flash" and state == "trigger")
        or (accessory == "wiper" and is_wiper_state and state in {0, 1, 2, 3})
    )

    if accessory not in VALID_ACCESSORIES or not is_valid:
        reject_command("accessory", accessory, "Gecersiz aksesuar komutu.")
        return

    execute_accessory_command(accessory, state)
    send_command_result(
        "accessory",
        accessory,
        "executed",
        "Komut Raspberry Pi üzerinde işlendi.",
    )


def main():
    apply_safe_state()

    Thread(target=telemetry_loop, daemon=True).start()
    Thread(target=wiper_loop, daemon=True).start()

    try:
        sio.connect(
            SERVER_URL,
            auth={
                "role": "raspi",
                "car_id": CAR_ID,
                "device_token": DEVICE_TOKEN,
            },
            retry= True,
        )
        sio.wait()
    except KeyboardInterrupt:
        print("[STOPPING] KeyboardInterrupt received")
    finally:
        apply_safe_state()
        if sio.connected:
            sio.disconnect()


if __name__ == "__main__":
    main()