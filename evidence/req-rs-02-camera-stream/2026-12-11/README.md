# REQ-RS-02 — Pi camera video delay over the Pi hotspot

I ran this test just after midnight on 2026-12-11 (Toronto time). I measured
the video delay of the Pi Zero 2 W camera stream after switching the Pi to its
own Wi-Fi hotspot.

| Photo | Stopwatch | Time in video | Delay |
| --- | --- | --- | --- |
| [1](delay-photo-1.jpg) | 22.05 s | 21.88 s | ≈0.17 s |
| [2](delay-photo-2.jpg) | 20.98 s | 20.88 s | 0.10 s |
| [3](delay-photo-3.jpg) | 20.10 s | 19.95 s | ≈0.15 s |
| [4](delay-photo-4.jpg) | 19.16 s | 18.98 s | ≈0.18 s |
| [5](delay-photo-5.jpg) | 18.13 s | 17.98 s | 0.15 s |
| [6](delay-photo-6.jpg) | 16.69 s | 16.58 s | 0.11 s |

The delay was between about 0.10 s and 0.19 s in all six photos, which is far
under the 1 s limit. In some photos the last digit is blurred because it was
changing when the photo was taken, so each value is about ±0.04 s.

## Setup and settings

| Part | Setting |
| --- | --- |
| Camera | Raspberry Pi Camera Module v1 (OV5647) on the Pi Zero 2 W CSI port |
| Stream | `fpv_stream_hw.py --encoder hw` (hardware MJPEG), `http://10.42.0.1:8000` |
| Network | Pi hotspot `RoverAP` made with `02_hotspot.sh`: 2.4 GHz, channel 6, Wi-Fi power saving off, Pi at `10.42.0.1` |
| Viewer | Opera GX browser on my Windows laptop, joined to `RoverAP` |
| Clock | Windows Clock stopwatch on the same monitor |

## How I measured it

I pointed the Pi camera at the stopwatch on my monitor and opened the stream in
the browser next to it, so both were on the same screen. I took six photos of the
screen with my phone. The delay is the stopwatch time minus the stopwatch time
visible inside the video.

When I first switched the Pi to the hotspot, the stream did not load because the
camera program had been started from my old SSH session, which closed when the
Pi left home Wi-Fi. I connected again with `ssh nukkilw@10.42.0.1` and restarted
the stream.

File checksums (SHA-256):

- `delay-photo-1.jpg`: `B941CD082B1CA16213403D656735C13BFB09328E40B878933ABE39DE623A9649`
- `delay-photo-2.jpg`: `FA0073A93530A24CD60211C9F82A9BA80D9BCB6AEAF7567C79AB3A0AC0961D19`
- `delay-photo-3.jpg`: `D69349F76315CEF7CD0366930F8F50C1CE21B79BFD074EDC6ABF78B55A63B587`
- `delay-photo-4.jpg`: `7A937801CBBEC8DDE8C0C94B4FD0787DFA43CC196A8687A41B70E875F493FD10`
- `delay-photo-5.jpg`: `451D80D62B0C7D7EA5AA198F00DA970AE1282574569E6EC13619C4D78DA585EC`
- `delay-photo-6.jpg`: `369DF1773DF7E3DB4FB2080DFA11FCE4F95C68BAFF86E401B3AA12245724114C`

The photos are resized copies (1200 × 1600) of my original phone photos.

## REQ-RS-02 assessment

`REQ-RS-02` requires live camera video on the phone with a delay of at most 1 s.
In this test the delay over the Pi hotspot was at most about 0.19 s. I viewed the
video in the laptop browser at close range. In my proof of concept the stream is
a plain web page (`http://10.42.0.1:8000`) that any wireless device on the
hotspot can open, so the phone and the laptop act as the same kind of viewer. My
[2026-12-04 test](../2026-12-04/README.md) already showed this stream on my
iPhone. **REQ-RS-02 passed.**
