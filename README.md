# Nothing OS 5.0 Global (Beta) — Infinix Note 30 (`X6833B`)

**Android 17** · **Beta `r6`** · **`3.70 GiB` Single ZIP** · **Wi-Fi Only (No SIM)** · **No Root**

[![Download Single ZIP](https://img.shields.io/badge/Download-Single%20ZIP%20(3.70%20GiB)-FF6600?style=for-the-badge&logo=sourceforge&logoColor=white)](https://sourceforge.net/projects/infinix-x6833b-roms/files/NothingOS-5.0/NothingOS5-C5.0-261112-1938-X6833B-Port-r6.zip/download)
[![Latest Release](https://img.shields.io/github/v/release/Rimsovannara/nothingos5_port_infinix_X6833B?style=for-the-badge&label=GitHub&color=d97706)](https://github.com/Rimsovannara/nothingos5_port_infinix_X6833B/releases/latest)

> **Important Beta Notice:** Boots cleanly with Wi-Fi, Bluetooth, Camera, Fingerprint, and 120 Hz display working, **but Mobile SIM / Cellular RIL does NOT work** (Android 17 dropped legacy `IRadio < 1.4` from X6833B's Android 12 vendor). For daily use with SIM calls & mobile data, choose [**OxygenOS 15**](https://github.com/Rimsovannara/oxygenos15_port_infinix_X6833B), [**HyperOS 3 Global**](https://github.com/Rimsovannara/hyperos3_global_port_infinix_X6833B), [**HyperOS 4 China**](https://github.com/Rimsovannara/hyperos4_port_infinix_X6833B), or [**AOSP Custom ROMs Hub (30 ROMs)**](https://github.com/Rimsovannara/aosp_roms_infinix_X6833B).

---

## Easy 1-Click Download (`r6` Beta)

- [**Download Nothing OS 5.0 `r6` Single ZIP (`3.70 GiB`)**](https://sourceforge.net/projects/infinix-x6833b-roms/files/NothingOS-5.0/NothingOS5-C5.0-261112-1938-X6833B-Port-r6.zip/download)
- **GitHub Release Notes:** [`experimental-r6`](https://github.com/Rimsovannara/nothingos5_port_infinix_X6833B/releases/latest)

<details>
<summary>Filename & SHA-256 Checksum</summary>

```text
File:   NothingOS5-C5.0-261112-1938-X6833B-Port-r6.zip
SHA256: 8d3767dfb2d7d89766573eaa85a305e5c1e0f1c5e33cd2e04cb9469e7144a255
```

</details>

---

## What Works & Known Issues

| Feature | Status (`r6`) |
| :--- | :--- |
| **Boot & UI** | Works (`153 s` first boot, `0` crashes) |
| **Display** | Works (`1080×2460 @ 120/90/60 Hz`, 12-bit LCD) |
| **Wi-Fi & BT** | Works |
| **FP & Camera** | Works (`0` fingerprint HAL deaths) |
| **SIM / Data** | **Not working** (A17 dropped `IRadio < 1.4`) |
| **32-bit Codecs** | Software codecs (64-bit-only userspace) |

---

## 4-Step Install Guide

**Requirements:** Unlocked bootloader, stock **Android 14 (`240703V808`)** base, and a custom recovery ([OrangeFox](https://github.com/Rimsovannara/ofox_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [TWRP](https://github.com/Rimsovannara/recovery_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [PBRP](https://github.com/Rimsovannara/pbrp_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [SHRP](https://github.com/Rimsovannara/shrp_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [Lineage](https://github.com/Rimsovannara/lineage_recovery_infinix_X6833B/releases/tag/v2.0-A14-240703V808)). Back up your data first.

1. **Download** the single `r6` ZIP above.
2. **Boot into Recovery** and **Install / Flash** the ZIP directly.
3. Tap **Wipe → Format Data** → type `yes`.
4. Tap **Reboot → System** (~2.5 min first boot).

> **Safety:** No root included. Only modifies `system`, `product`, and `system_ext` on the active slot — never touches `vendor`, `boot`, `vendor_boot`, `proinfo`, or `nvram`; auto-backs up `vbmeta`.

---

## Other `X6833B` ROMs & Recoveries

| ROM | Download |
| :--- | :---: |
| [**OxygenOS 15 Global**](https://github.com/Rimsovannara/oxygenos15_port_infinix_X6833B)<br>Android 15 · `r10` · Full HW, Power key fixed | [**ZIP**](https://sourceforge.net/projects/infinix-x6833b-roms/files/OxygenOS-15/OxygenOS15-CPH2605_15.0.0.2000_EX01-X6833B-Port-r10.zip/download) |
| [**HyperOS 4 China**](https://github.com/Rimsovannara/hyperos4_port_infinix_X6833B)<br>Android 17 · `r8` · 120 Hz, Liquid Glass | [**ZIP**](https://sourceforge.net/projects/infinix-x6833b-roms/files/HyperOS4-China/HyperOS4-OS4.0.4.0.XOJCNXM-X6833B-Experimental-Port-r8.zip/download) |
| [**HyperOS 3 Global**](https://github.com/Rimsovannara/hyperos3_global_port_infinix_X6833B)<br>Android 16 · `r3` · Global GMS, Full HW | [**ZIP**](https://sourceforge.net/projects/infinix-x6833b-roms/files/HyperOS3-Global/HyperOS3-Global-OS3.0.308.0.WNFMIXM-X6833B-Port-r3.zip/download) |
| [**AOSP Custom ROMs Hub**](https://github.com/Rimsovannara/aosp_roms_infinix_X6833B)<br>Android 15–17 · `r7` · 30 ROMs | [**Hub**](https://sourceforge.net/projects/infinix-x6833b-roms/files/) |
| [**Nothing OS 5.0 Global**](https://github.com/Rimsovannara/nothingos5_port_infinix_X6833B)<br>Android 17 · `r6` · Beta (Wi-Fi only, no SIM) | [**ZIP**](https://sourceforge.net/projects/infinix-x6833b-roms/files/NothingOS-5.0/NothingOS5-C5.0-261112-1938-X6833B-Port-r6.zip/download) |
| [**Pyongyang 2407 Modernized**](https://github.com/Rimsovannara/pyongyang2407_port_infinix_X6833B)<br>Android 17 · `r2` · crDroid + 2407 media | [**ZIP**](https://sourceforge.net/projects/infinix-x6833b-roms/files/Pyongyang-2407/Pyongyang2407-Modernized-A17-X6833B-r2.zip/download) |

**A14 Recoveries:** [OrangeFox](https://github.com/Rimsovannara/ofox_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [TWRP](https://github.com/Rimsovannara/recovery_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [PBRP](https://github.com/Rimsovannara/pbrp_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [SHRP](https://github.com/Rimsovannara/shrp_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [Lineage](https://github.com/Rimsovannara/lineage_recovery_infinix_X6833B/releases/tag/v2.0-A14-240703V808)
