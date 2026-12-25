# OpenCase

OpenCase investigates whether the Soundcore Liberty 4 Pro charging case (A3954) can control music directly from its display and touch bar. The long-term goal is native playback, volume and track controls with a two-click Windows installer and no companion app required for daily use.

> **Experimental research.** This repository contains diagnostic tools and research notes. There is no installable firmware, flashing tool or verified recovery procedure. Do not flash a working case or use earbud firmware on it.

## What we verified

Tests used one A3954 case running 01.58, both earbuds running 04.29, Android 17 and Soundcore 5.0.45. Hardware revision is unknown. Results may differ on other units.

| Observation | Evidence |
| --- | --- |
| Remote Camera uses Bluetooth Classic HID | Android received Consumer Control Volume Decrement. It triggered the shutter in the camera app and lowered media volume outside it, even with Soundcore stopped. |
| Earbud controls use AVRCP | Pause, play and next track produced separate Pass Through commands. Volume changes arrived as notifications. |
| ANC state arrives over RFCOMM | The parser decoded two full states and ten unsolicited changes. During short runs the phone received about one update per second. Individual swipes may be skipped. |
| The phone sees one Bluetooth peer | The same Liberty address served HID and AVRCP across the observed connections. The internal path between the case and earbuds is still unknown. |

The HID descriptor advertises additional controls. Whether the case can invoke them remains an open question. The case controller, OTA format, update transport and recovery path are also unconfirmed.

## Run the offline tests

Use Python 3.11 or newer from the repository root. Tests use synthetic inputs and the standard library. They require no hardware or network connection.

~~~console
python -m unittest discover -s tests -v
~~~

For an offline summary of an authorized local firmware file, place it under the ignored private/ directory and run the following command.

~~~console
python tools/inspect_blob.py private/case.bin
~~~

Keep its output local. It includes a short file prefix. The inspector calculates SHA-256 and block entropy without modifying the input.

## Tools and research notes

- [Experiment log](EXPERIMENTS.md) and [HID and AVRCP analysis](docs/S1.3.md) document measured results, methods and limitations.
- [Device profile](devices/a3954/DEVICE.md), [sources](docs/RESEARCH.md) and [progress](PROGRESS.md) distinguish this unit from third-party observations.
- [Capture guide](docs/FIRST_SESSION.md) covers optional Android and Windows diagnostics. The detailed research notes are in Russian.
- [Tools](tools/) include offline parsers, a passive Android key monitor and USB inventory utilities.

Live diagnostics require your own phone and authorized USB debugging. Some scripts expect adb.exe under private/platform-tools/ and tshark.exe under private/ws/App/Wireshark/. Obtain [Android Platform Tools](https://developer.android.com/tools/releases/platform-tools) and [Wireshark](https://www.wireshark.org/download.html) separately. Neither is bundled.

## Roadmap

1. Trace the case-to-earbud command path and verify gesture timing.
2. Identify the case controller, obtain an authorized original case image and establish a recovery procedure.
3. Validate a reversible media-control prototype, then evaluate native implementation on a spare case.
4. Build a Windows installer with compatibility checks and rollback once those prerequisites are met.
5. Add other models through independently verified profiles.

See the [roadmap](docs/ROADMAP.md) and [task list](TASKS.md) for milestones and safety requirements.

## Privacy and licensing

Keep raw Bluetooth captures, Android bug reports, APKs, firmware, keys and device identifiers out of Git. Use synthetic fixtures for tests. Never replay captured commands against a device.

OpenCase is an independent project with no affiliation with Soundcore or Anker. No distribution license has been selected for OpenCase. Third-party projects were consulted for research. Their source code, SDKs and binaries are excluded. See the [version and license register](docs/RESEARCH.md).
