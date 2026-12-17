# Smart Irrigation & IoT Hardware Integration Architecture (ESP32 / Arduino + MQTT)

## Overview
AgriSmart AI includes a hardware-compatible Smart Irrigation module (`apps.irrigation`) that supports both:
1. **Virtual Simulation Mode (`is_simulated=True`)**: Generates realistic soil moisture, temperature, and humidity telemetry packets via `POST /api/irrigation/{id}/simulate-reading/`.
2. **Real ESP32 / Arduino Hardware Mode (`is_simulated=False`)**: Receives sensor telemetry over HTTP (`POST /api/irrigation/{id}/ingest/`) or via an MQTT broker bridge subscribed to `MQTT_TOPIC_PREFIX` (`agrismart/sensors/<device_code>`).

## Safety Interlock (Mandatory Explicit User Authorization)
- **Never activate physical irrigation automatically without prior explicit authorization.**
- Manual pump toggles (`ON` / `OFF`) require `explicit_user_authorization: true` in `POST /api/irrigation/{id}/control/`.
- Automatic threshold rules (`soil_moisture_pct < moisture_threshold_min`) only execute when the farmer has explicitly authorized `auto_mode` via `action: "SET_AUTO"` (`auto_authorized=True`).
- Every state transition is logged in `IrrigationLog` with timestamp, trigger source, reason, and authorizing user.

## ESP32 / Arduino Reference Payload (JSON)
```json
{
  "device_code": "ESP32-WGL-01",
  "soil_moisture_pct": 31.4,
  "temperature_c": 29.8,
  "humidity_pct": 64.0,
  "is_simulated": false
}
```

## MQTT Broker Bridge Pattern
```text
[ESP32 + Capacitive Soil Moisture + DHT22 + Relay]
        |  MQTT Publish: agrismart/sensors/ESP32-WGL-01
        v
[Mosquitto MQTT Broker (localhost:1883)]
        |  Python paho-mqtt worker
        v
[Django REST API: POST /api/irrigation/{id}/ingest/]
        |  Evaluates user-authorized rules only
        v
[Relay Command Topic: agrismart/actuators/ESP32-WGL-01]
```
