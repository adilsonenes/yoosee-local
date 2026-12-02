# Getting local video (RTSP) from a Yoosee/Gwell camera

What worked on this camera (ONVIF reports `Model: IPC`, `FirmwareVersion: 33.00.25`,
hostname `GWIPC-xxxxxxxxxx`, MAC prefix `F0:A8:82`).

## 1. Turn on "NVR connection" and set an NVR password

In the Yoosee app: camera settings → NVR connection → on, and set a password.

**The password must be letters and digits only.** With any special character (even `_`) the
RTSP server answers `401` and then `400 Bad Request` forever. A random wrong password gives the same
`400`, so `400` means "wrong password" on this firmware (realm `HIipCamera`).

Recent Yoosee app versions *require* a special character, which this firmware refuses. The
Android app **6.41.1** (May 2026) still accepted a letters-and-digits password.

Resetting the camera turns NVR connection off again.

## 2. RTSP URLs

| URL | Stream |
|---|---|
| `rtsp://admin:PASSWORD@CAMERA_IP:554/onvif1` | H.264 1280×720 + G.711 A-law audio |
| `rtsp://admin:PASSWORD@CAMERA_IP:554/onvif2` | H.264 640×360 |

**UDP only.** `-rtsp_transport tcp` fails with `Nonmatching transport`.

```
ffprobe -rtsp_transport udp rtsp://admin:PASSWORD@CAMERA_IP:554/onvif1
```

ONVIF is on port **5000** (open only while NVR connection is active and the camera is "unlocked",
see below).

## 3. go2rtc

See [../go2rtc/go2rtc.yaml](../go2rtc/go2rtc.yaml). It re-streams to WebRTC/MSE in the browser and as
`rtsp://<pi>:8554/camera` for other players.

## 4. The catch: the camera needs internet at boot

After each power-up the camera keeps RTSP **locked** (`405` to everything, port 5000 closed) until it
has talked to the manufacturer's cloud. If you block its internet, local video works only until the
next power cut. Details: [cloud-handshake.md](cloud-handshake.md).

Check the state with:

```
python3 tools/rtsp-state.py CAMERA_IP --wait 120
```
