# yoosee-local

**Goal: make a cheap Yoosee / Gwell Wi-Fi camera work 100% locally, without the manufacturer's cloud.**

🇧🇷 [Leia em português](README.pt-BR.md)

## Status

| | |
|---|---|
| ✅ Local video (RTSP → go2rtc on a Raspberry Pi, viewable in the browser) | works |
| ✅ Route and record the camera's traffic through the Pi ([camera-pi](camera-pi/)) | works |
| ❌ Local video **after a power cut without internet** | **fails**: RTSP stays locked until the camera talks to the cloud |
| ❌ Change password / Wi-Fi without the app | fails: app talks only to the cloud; ONVIF can't do it |

The key finding: after every boot the camera answers **`405 Method Not Allowed`** to every RTSP
request and keeps ONVIF (port 5000) closed until it finishes an **encrypted** handshake with
`*.cloudlinks.cn` servers. Details in [docs/cloud-handshake.md](docs/cloud-handshake.md).

## The camera

- Sold as "Yoosee" (app Yoosee), made by Gwell. Hostname `GWIPC-xxxxxxxxxx`, MAC prefix `F0:A8:82`.
- ONVIF: `Model: IPC`, `FirmwareVersion: 33.00.25`, H.264 1280×720 + G.711 A-law.
- RTSP on 554 (`/onvif1`, `/onvif2`), **UDP only**; ONVIF on 5000.

Have a camera that reports the same? Please open an issue with your model and firmware.

## Contents

- [docs/local-video.md](docs/local-video.md): how to get RTSP working (password rules, URLs, go2rtc).
- [docs/cloud-handshake.md](docs/cloud-handshake.md): what the camera does at boot, packet format, what was ruled out.
- [go2rtc/go2rtc.yaml](go2rtc/go2rtc.yaml): working go2rtc config for a Raspberry Pi.
- [camera-pi/](camera-pi/): turn a Raspberry Pi into the camera's router (hostapd + dnsmasq + tcpdump) without extra hardware.
- [tools/rtsp-state.py](tools/rtsp-state.py): tells whether the RTSP server is locked or unlocked.

## Help wanted

- Has anyone **dumped the firmware** of a Gwell camera with this firmware line (33.00.x)?
  What gates the RTSP server on the cloud login?
- Is there a `device.config` / `custom_setting.ini` setting that lets RTSP start without the cloud?
- Has anyone documented the `cloudlinks` / `iotvideo` protocol or its keys?
- Any way to change the NVR password or Wi-Fi locally?

Issues and pull requests are welcome, in English or Portuguese.

## Related

- [AlexxIT/go2rtc](https://github.com/AlexxIT/go2rtc)
- [faust93's gist on a Gwell (Yoosee firmware) camera](https://gist.github.com/faust93/8f857b2bc3f94b79ba1a275f8ed630a9): SPI flashing, rc.local, SD card hooks

## License

MIT. Use at your own risk; opening or re-flashing your camera can brick it.
