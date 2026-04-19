# Hardware Connection Guide

This dashboard reads live data from an MQTT broker.

It can also read live sensor output directly from a USB serial device in supported browsers.

## 0. Direct USB mode

If your hardware is connected by USB and does not publish MQTT:

1. Run the app
2. Open it in Chrome or Edge on desktop
3. Click `Connect USB Device`
4. Choose your COM port
5. The dashboard will start reading serial lines from the device

Supported serial formats:

```json
{"gas":325,"temp":31.5,"hum":68,"pressure":1009.2,"vibration":0.24,"flame":0}
```

or:

```text
gas=325,temp=31.5,hum=68,pressure=1009.2,vibration=0.24,flame=0
```

## 1. How the dashboard connects

- Broker URL comes from `VITE_MQTT_BROKER_URL`
- Topic comes from `VITE_MQTT_TOPIC`
- Default broker: `wss://broker.hivemq.com:8884/mqtt`
- Default topic: `mine/safety`

If you want to use your own broker:

1. Copy `.env.example` to `.env`
2. Change the values
3. Restart the Vite app

Example `.env`:

```env
VITE_MQTT_BROKER_URL=wss://broker.hivemq.com:8884/mqtt
VITE_MQTT_TOPIC=mine/safety
```

## 2. What your hardware must send

Your device should publish JSON messages to the MQTT topic.

Example payload:

```json
{
  "gas": 325,
  "temp": 31.5,
  "hum": 68,
  "pressure": 1009.2,
  "vibration": 0.24,
  "flame": 0,
  "alert": false,
  "fan": 45,
  "worker": "Miner-01",
  "timestamp": "2026-04-06T10:30:00Z"
}
```

## 3. Accepted field names

The dashboard accepts these names:

- Gas: `gas`, `gas_ppm`, `gasLevel`
- Temperature: `temp`, `temperature`, `t`
- Humidity: `hum`, `humidity`, `h`
- Pressure: `pressure`, `press`, `p`, `barometricPressure`
- Vibration: `vibration`, `vibe`, `vibrationLevel`, `v`
- Flame: `flame`, `fire`, `flameDetected`, `f`
- Alert: `alert`, `warning`, `alarm`
- Fan: `fan`, `fanSpeed`, `fan_percent`, `fanPct`
- Worker id: `worker`, `workerId`, `id`
- Timestamp: `timestamp`, `ts`, `time`

## 4. Important note about real hardware

This React app connects to MQTT over WebSocket.

- If your hardware can publish MQTT directly over Wi-Fi, send data to the same broker/topic and the dashboard will update.
- If your hardware uses USB or serial only, this frontend can read it directly in supported browsers using the USB port connection.

## 5. ESP32 flow

Typical setup for ESP32:

1. Read sensors on the ESP32
2. Connect ESP32 to Wi-Fi
3. Publish JSON to the MQTT topic every few seconds
4. Open this dashboard with `npm run dev`

## 6. Quick test without hardware

You can test by publishing a sample JSON message from any MQTT client to your topic. Once the dashboard receives it, the status should change to connected and the sensor cards should update.
