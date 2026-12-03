# UltraSkellyAdvanced 0.30.1-beta2

Experimental Pi 3 image update.

- Fixes the setup hotspot disappearing on Raspberry Pi 3B/3B+ by disabling PMF on the setup hotspot. Password protection remains enabled.
- Adds a warning before Scan again on Pi 3B/3B+, explaining that the phone may disconnect and how to reconnect. Cancelling leaves the hotspot running.

The hotspot fix was confirmed on a Raspberry Pi 3 Model B. Pi 3B+ and Pi 4 hardware confirmation is still pending. Pi 4 hotspot settings are unchanged.

Flash this image to an SD card. Join UltraSkellyAdvanced-Setup with password dadtech1, then open http://192.168.4.1.

This is a prerelease. The stable release and automatic update feeds are unchanged.
