# Nothing OS 5.0 Global (Beta) — Infinix Note 30 (`X6833B`)

**Android 17** · **Beta `r6`** · **`3.70 GiB` Single ZIP** · **Wi-Fi Only (No SIM)** · **No Root**

[![Download Single ZIP](https://img.shields.io/badge/Download-Single%20ZIP%20(3.70%20GiB)-FF6600?style=for-the-badge&logo=sourceforge&logoColor=white)](https://sourceforge.net/projects/infinix-x6833b-roms/files/NothingOS-5.0/NothingOS5-C5.0-261112-1938-X6833B-Port-r6.zip/download)
[![Latest Release](https://img.shields.io/github/v/release/Rimsovannara/nothingos5_port_infinix_X6833B?style=for-the-badge&label=GitHub&color=d97706)](https://github.com/Rimsovannara/nothingos5_port_infinix_X6833B/releases/latest)

> **Important Beta Notice:** Boots cleanly with Wi-Fi, Bluetooth, Camera, Fingerprint, and 120 Hz display working, **but Mobile SIM / Cellular RIL does NOT work** (Android 17 dropped legacy `IRadio < 1.4` from X6833B's Android 12 vendor). Intended for Wi-Fi-only testing.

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

**Requirements:** Unlocked bootloader, stock **Android 14 (`240703V808`)** base, and a custom recovery (OrangeFox / TWRP / PBRP / SHRP / Lineage). Back up your data first.

1. **Download** the single `r6` ZIP above.
2. **Boot into Recovery** and **Install / Flash** the ZIP directly.
3. Tap **Wipe → Format Data** → type `yes`.
4. Tap **Reboot → System** (~2.5 min first boot).

> **Safety:** No root included. Only modifies `system`, `product`, and `system_ext` on the active slot — never touches `vendor`, `boot`, `vendor_boot`, `proinfo`, or `nvram`; auto-backs up `vbmeta`.

---

*Ported, maintained, and live-verified on real `X6833B` hardware by **RimSovannra**.*
