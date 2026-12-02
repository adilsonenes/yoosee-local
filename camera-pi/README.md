# camera-pi: route the camera through a Raspberry Pi

Creates a second Wi-Fi network on the Pi's **built-in** Wi-Fi (no extra adapter), so the camera's
traffic goes through the Pi. You can then record it, cut its internet with one iptables rule, or
redirect its servers.

Tested on a Raspberry Pi 3 B+ (Raspberry Pi OS 11, dhcpcd) that stays connected to the home Wi-Fi
on `wlan0` at the same time. The chip supports one client + one AP **on the same channel**, so set a
fixed channel on your router and use the same one in `camera-pi.conf`.

## Install

```
sudo apt install hostapd tcpdump        # dnsmasq-base is usually already there
sudo systemctl mask hostapd             # we use our own unit
sudo install -m 755 camera-ap /usr/local/sbin/camera-ap
sudo install -m 600 camera-pi.conf /etc/hostapd/camera-pi.conf   # edit channel + passphrase
sudo cp systemd/*.service /etc/systemd/system/                    # edit the camera MAC in camera-dns
mkdir -p ~/camera-cap
sudo systemctl daemon-reload
sudo systemctl enable --now camera-ap camera-dns camera-cap
```

Then move the camera to the `camera-pi` network with the Yoosee app (settings → network).

## Pitfall: dhcpcd steals the new interface

On Raspberry Pi OS, dhcpcd starts `wpa_supplicant` on any new wireless interface, which turns
`uap0` back into a client and the network never shows up (`iw dev uap0 info` says `type managed`).
Fix: put this as the **first line** of `/etc/dhcpcd.conf` and run `sudo dhcpcd -n`:

```
denyinterfaces uap0
```

## Pitfall: hostapd 404 on Debian 11

If `apt install hostapd` fails with 404 on `security.debian.org`, install the main-archive version:
`sudo apt install hostapd=2:2.9.0-21+deb11u2`.

## Useful commands

```
cat /var/lib/misc/camera-pi.leases                         # did the camera join?
sudo iptables -I FORWARD -s 192.168.50.10 -j DROP          # cut its internet
sudo iptables -D FORWARD -s 192.168.50.10 -j DROP          # give it back
sudo tcpdump -nr ~/camera-cap/cap.pcap00 host 192.168.50.10 and not port 554
```

**Do not publish raw captures**: they contain your camera's ID and session data.

## Undo

Move the camera back to your normal Wi-Fi first (otherwise it is left without a network), then:

```
sudo systemctl disable --now camera-cap camera-dns camera-ap
```
