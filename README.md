# SmartXCar — Real-Time Web-Controlled IoT Vehicle & Telemetry System

**Raspberry Pi 4 · Python (`gpiozero`, Multithreading, `python-socketio`) · Flask-SocketIO WebSockets · Fail-Safe Hardware Control · Docker / Gunicorn / Dokploy VPS Architecture**

*Bartu Çakır — Electronics & Communication Engineering, Kocaeli University*

---

## 1. System Architecture

**SmartXCar** is an end-to-end real-time IoT vehicle control and telemetry platform connecting a browser dashboard to a **Raspberry Pi 4** vehicle client over persistent bi-directional WebSockets (`Socket.IO`) routed through a containerized **Flask-SocketIO** server deployed with **Docker, Gunicorn, and Dokploy** on an Ubuntu VPS.

```text
[ Browser Control Dashboard ]
        │  Socket.IO (drive_command / accessory_command)
        ▼
[ Flask-SocketIO Server (Docker / Gunicorn / Ubuntu VPS) ]
        │  Authenticated Device Channel (CAR_ID + DEVICE_TOKEN)
        ▼
[ Raspberry Pi 4 Client (raspberry_pi/pi_client.py) ]
        │  Thread-Safe GPIO Lock + Fail-Safe Braking
        ▼
[ L298N Motor Driver · HC-SR04 Ultrasonic · Rain Sensor · SG90 Servo · Headlights · Buzzer ]
```

<p align="center">
  <img src="figures/web_control_dashboard.png" width="90%" alt="SmartXCar live web control dashboard" />
</p>

---

## 2. Embedded Hardware & Safety Engineering (`raspberry_pi/pi_client.py`)

- **Authenticated Device Connection:** Enforces strict startup validation of `SERVER_URL`, `CAR_ID`, and `DEVICE_TOKEN` via environment variables (`.env` never committed to source control).
- **Command Whitelisting & Validation:** Strictly validates incoming payloads against `VALID_DRIVE_COMMANDS = {"forward", "backward", "left", "right", "stop"}` and `VALID_ACCESSORIES = {"horn", "headlights", "flash", "wiper"}` (with explicit integer type checks preventing boolean coercion), reporting execution/rejection status via `command_result`.
- **Thread-Safe H-Bridge Switching & Dead-Time Protection:** Protects motor outputs (`GPIO 17, 27, 22, 23`) with a `threading.Lock()` and inserts a `50 ms` stop dead-time (`sleep(0.05)`) on direction reversals to prevent shoot-through / current spikes on the L298N driver.
- **Fail-Safe Braking (`apply_safe_state`):** Automatically stops all motors, silences the horn, and centers the wiper servo on startup, `disconnect` events, `KeyboardInterrupt`, or uncaught exit (`finally` guard).
- **Concurrent Telemetry & Actuator Loops:** Background daemon threads stream ultrasonic obstacle distance (`HC-SR04`, `GPIO 5/6`) and digital rain state (`GPIO 13`) every `2 s` (`telemetry_update`) while driving a 3-speed `SG90` wiper servo (`GPIO 12`) without blocking drive commands.

<p align="center">
  <img src="figures/hardware_wiring_rpi4.jpg" width="46%" alt="Raspberry Pi 4, L298N, HC-SR04, rain sensor and servo wiring" />
  <img src="figures/vehicle_prototype.jpg" width="48%" alt="Assembled SmartXCar hardware prototype" />
</p>

---

## 3. GPIO Pinout Map (Raspberry Pi 4 BCM)

| Subsystem | Component | BCM Pin(s) |
| :--- | :--- | :--- |
| Drive Motors | L298N H-Bridge (`IN1`–`IN4`) | `GPIO 17, 27, 22, 23` |
| Obstacle Telemetry | HC-SR04 Ultrasonic (`TRIG` / `ECHO`) | `GPIO 5` / `GPIO 6` |
| Weather Telemetry | Digital Raindrop Sensor | `GPIO 13` |
| Wiper Actuator | SG90 Angular Servo (`-90° .. +90°`) | `GPIO 12` |
| Lighting & Audio | Headlight LEDs / Active-Low Buzzer | `GPIO 26` / `GPIO 19` |

---

## 4. Quick Start (Raspberry Pi Client)

```bash
cd raspberry_pi
pip install -r requirements.txt
cp .env.example .env   # Fill in SERVER_URL, CAR_ID, and DEVICE_TOKEN
python pi_client.py
```

---

## 5. Repository Structure

```text
├── raspberry_pi/
│   ├── pi_client.py         # Real-time Socket.IO Raspberry Pi 4 vehicle controller & telemetry client
│   ├── requirements.txt     # Python dependencies (python-socketio, gpiozero, python-dotenv)
│   └── .env.example         # Environment variable template (no credentials committed)
├── web_prototype/           # Early browser UI control panel prototype (HTML/CSS/JS)
└── figures/                 # Live web dashboard screenshot, RPi 4 wiring & assembled prototype
```
