# Mi 6 engineering notes

These notes summarize maintainer-provided observations as of December 8, 2026. Tests span different development builds; they do not describe a single released configuration.

## Native Fedora boot

The stock Qualcomm boot chain starts EDK2 UEFI, then rEFInd, GRUB, the Linux kernel, device tree and initramfs, and finally the Fedora ARM64 root filesystem on internal UFS. Fedora 45 and KDE Plasma on Wayland have been demonstrated. The custom-patched 6.0.0-sagit-fedora kernel is mainline-derived, not current unmodified upstream Linux. SELinux enforcing is disabled during development. A reproducible release and recovery procedure remain to be prepared.

## Graphics

The Adreno 540 runs Mesa Freedreno FD540 with DRM/KMS and hardware-accelerated OpenGL desktop compositing. Display, backlight, touch and rotation work. The validated WLED setup uses sinks 0 and 1 at 20 mA. GPU frequency and voltage qualification, thermal behavior and responsiveness need further work. Vulkan is not claimed. Freedreno and Mesa are upstream community projects.

## USB-C and power

Linux TCPM, Qualcomm DWC3, PMI8998 boost, SMB1381 charger coordination, RRADC monitoring and fault interlocks participate in docking. A data host can also be a power sink: the tested powered dock supplied charging while keyboard and mouse remained connected. The successful boost test measured approximately 5.059 V. Switching back to internal boost and returning to peripheral mode were demonstrated. Keep the 500 mA sink limit; these tests do not establish universal dock compatibility or certification. A later reinsertion caused a lockout; a recovery test restored connectivity but did not exercise the specific failure branch. Further testing is needed.

## Stereo audio and speaker safety

The AAC speaker variant uses a TFA9888 amplifier. Investigation showed that direct TDM playback with the CoolFlux DSP held in reset and the factory bypass_dual use case avoids the previous unwanted shutdown. ALSA, PipeWire and WirePlumber provide the playback stack. Two tuning revisions used independent channel balancing, high-pass filtering and peak and RMS limits. Bottom-speaker loudness improved while the earpiece stayed conservatively limited.

The CoolFlux adaptive protection is bypassed. Signal limits and retained electrical fault handling are not a replacement for factory thermal and excursion protection. Do not increase earpiece output, enable bass boost, exceed 100% software volume or make unvalidated gain changes. KDE 150% amplification produced distortion. The experimental configuration is not confirmed in the default boot entry; microphone and USB audio remain unverified.

## Haptics

An experimental adaptation of David Heidelberg's PMI8998 haptics work drove the 200 Hz actuator with a 45 ms pulse at approximately 1.04 V. Output stopped after the pulse, with zero short-circuit IRQs in the reported test. A factory-derived 800 mA current limit, eight-cycle short-circuit debounce, confirmed-short latch-off, static braking and a conservative voltage ceiling were used. Desktop integration and broader validation remain pending.

## Wi-Fi stability

A patch addressed split A-MSDU receive handling in ath10k_snoc, where the driver could enter rx_confused and stop receiving. In the reported experimental test, continuation worked, download speed reached approximately 93 Mbps, connectivity persisted beyond ten minutes and no rx_confused errors, firmware crashes or receive recovery attempts were reported. This runtime test does not resolve all startup instability.

## H.264 playback

An incomplete codec installation caused the old playback issue. RPM Fusion ARM64 multimedia packages including libavcodec-freeworld and an FFmpeg update enabled software playback. An offline test decoded 214 frames, and the maintainer confirmed the video in Dragon Player. This does not establish hardware video acceleration.

## Modem and validation

QRTR, diag-router, rmtfs, pd-mapper, tqftpserv and Qualcomm remoteproc support firmware startup, but intermittent DOG_HB resets remain. On failing boots the watchdog occurred roughly 16 seconds after readiness, before the first WLAN QMI capability response. A service-timing issue is a hypothesis, not a confirmed root cause. Cellular registration, SIM, calls, SMS, data and GPS remain separate unverified functions. Record build, configuration, physical outcome and limitations for every new test.
