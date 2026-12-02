#!/usr/bin/env python3
"""Tell whether a Yoosee/Gwell camera's local RTSP server is unlocked.

Locked (no cloud handshake yet): every request gets "405 Method Not Allowed",
and the ONVIF port 5000 is closed.  Unlocked: OPTIONS gets "200 OK".

Usage: python3 rtsp-state.py CAMERA_IP [--wait SECONDS]
"""
import socket, sys, time


def rtsp_status(ip):
    try:
        s = socket.create_connection((ip, 554), 4)
        s.send(("OPTIONS rtsp://%s:554/onvif1 RTSP/1.0\r\nCSeq: 1\r\n\r\n" % ip).encode())
        s.settimeout(4)
        line = s.recv(200).decode(errors="replace").splitlines()[0]
        s.close()
        return line
    except Exception as e:
        return "no answer (%s)" % type(e).__name__


def port_open(ip, port):
    try:
        socket.create_connection((ip, port), 2).close()
        return True
    except OSError:
        return False


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    ip = sys.argv[1]
    wait = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--wait" else 0
    end = time.time() + wait
    while True:
        st = rtsp_status(ip)
        onvif = "open" if port_open(ip, 5000) else "closed"
        state = "UNLOCKED" if " 200 " in st + " " else ("LOCKED" if " 405 " in st else "?")
        print("%s  RTSP: %s | ONVIF 5000: %s | %s" % (time.strftime("%H:%M:%S"), st, onvif, state))
        if state == "UNLOCKED" or time.time() >= end:
            break
        time.sleep(10)


if __name__ == "__main__":
    main()
