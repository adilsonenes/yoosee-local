# Why the camera needs the cloud to stream locally

Observed on 2026-12-02 by routing the camera through a Raspberry Pi
([camera-pi](../camera-pi/)) and recording its traffic with tcpdump.

## The symptom

After a power cut, with the camera's internet blocked (MAC filter on the router):

- the camera joins Wi-Fi normally and gets its usual IP;
- port 554 accepts connections, but **every RTSP request gets `405 Method Not Allowed`**,
  even `OPTIONS`, with or without credentials:

```
RTSP/1.0 405 Method Not Allowed
CSeq: 1
Allow: OPTIONS, DESCRIBE, SETUP, TEARDOWN, PLAY, PAUSE, GET_PARAMETER, SET_PARAMETER,USER_CMD_SET
```

- the ONVIF port **5000 is closed** (it is open when "NVR connection" is active);
- this state lasted for hours (no timeout fallback was seen).

As soon as internet access was allowed again, RTSP answered `200 OK` and port 5000 opened,
**without rebooting the camera**.

`tools/rtsp-state.py` checks this state.

## Boot sequence with internet (times in seconds after DHCP)

| t | What happens |
|---|---|
| 0.0 | DHCP done |
| +3.3 | UDP to `1.178.39.101:18443` (68 bytes) and DNS query to **hard-coded `119.29.29.29`** for `list.iotvideo.cloudlinks.cn` |
| +3.4 | server answers (56 bytes) |
| +3.6 | DNS answer: `119.8.83.105`, `1.178.44.143`, `1.178.45.183` |
| +3.7 | 164-byte packet to `:18443` (looks like a key exchange), 40-byte probes to the three hosts on UDP `51701` (each answers 176 bytes) |
| +3.8 … +4.9 | encrypted exchange with `:18443`, about 5 KB in total (packets of 847, 1032, 537, 400, 929, 476, 380 bytes…) |
| **≤ +6** | **RTSP answers `200 OK`** (first check after the handshake; the check 10 s earlier, during boot, got no answer) |
| +8.2 | DNS to **hard-coded `114.114.114.114`** for `vp-0511-d03-n03.cloudlinks.cn` and `google.com`, UDP to `:51702` |

Notes:

- The camera **ignores the DNS server given by DHCP** and uses `119.29.29.29` (DNSPod) and
  `114.114.114.114`. Query names use random upper/lower case (DNS 0x20).
- Earlier, while running, it also talked to `119.8.137.120:8443` (UDP).
- On the LAN it answers the app's discovery: UDP from port `37616` to the app's port `8900`,
  102-byte packets starting with `70 03 66 00` (`0x66` = 102 = length).

## Packet format seen on :18443

```
byte 0     0x7f (or 0x7e on the largest packets)
byte 1     message type (seen: 0x01, 0x02, 0x0c, 0x0d; 0xa6 on 0x7e packets)
bytes 2-3  total UDP payload length, little-endian (0x0044 = 68, 0x00a4 = 164, 0x034f = 847)
rest       high-entropy data
```

The first packets contain a few repeated 8-byte blocks (`fcd4f19a 43f516ee` ×4), but from the
164-byte packet onwards everything looks encrypted. **Replaying or faking the server does not look
possible without the keys from the firmware.**

## What was tried / ruled out

- **Fake the cloud from the Pi**: blocked by the encryption above.
- **SD-card config** (`ceshi.ini`, `rtsp = 1`): that trick is for V380 cameras. On Gwell firmware
  documented elsewhere, the SD card is only read with the reset button held at boot
  (`gwell_config/custom_setting.ini` → `/rom/device.config`, and RSA-signed `upg.bin.enc`).
  Untested on this camera.
- **Telnet**: closed. On a similar Gwell build it is commented out in `/etc/init.d/rcS` and needs
  re-flashing the SPI chip.
- **ONVIF**: answers reads without a password, but `GetUsers` is not implemented and
  `Dot11Configuration` is false, so it cannot change the password or Wi-Fi.
- **Open ports** (TCP 21, 23, 80, 81, 443, 2323, 8000, 8080, 8899, 9527, 9530, 9999…): only 554 and 5000.

## Ideas (help wanted)

1. **Read the SPI flash** (CH341A + SOIC8 clip), back it up, find what gates the RTSP server on the
   cloud login, and patch it (or enable telnet).
2. Find whether a known value in `device.config` / `custom_setting.ini` makes RTSP start without the cloud.
3. Find the keys of the cloudlinks/iotvideo protocol in the firmware and write a local "fake cloud".
