#!/usr/bin/env python3
"""Nothing OS 5.0 Global (Android 17 / Pacman C5.0-261112-1938) -> Infinix Note 30 (X6833B) Porting Engine.

Adapts Nothing Phone (2a)'s clean MediaTek 3-partition Android 17 build (system, product, system_ext)
for Infinix Note 30 (X6833B / Helio G99 MT6789 / Android 12 VNDK 31 vendor / Linux 5.10):
  1. Removes Pacman/Aerodactyl/UDFPS/UWB hardware-conflict overlays while keeping all Nothing OS 5.0 apps & GMS.
  2. Patches build.props for X6833B (460dpi, IPS LCD, Skia Vulkan HWUI, Kawase blur, 120Hz SF pacing, VNDK 31, ADB).
  3. Applies Linux 5.10 BPF/apexd init shims & installs Helio G99 Champion 120Hz init.x6833b_nothingos5.rc.
  4. Registers VNDK 31 in system_ext VINTF manifest.
  5. Patches 64-bit & 32-bit libutils.so (Android 17 epoll_pwait2 -> epoll_pwait trampoline for Linux 5.10!).
  6. Patches libsurfaceflinger.so (HWC 2.3 getDisplayConnectionType).
  7. Compiles & installs signed X6833BFrameworkResOverlay.apk (12-bit IPS LCD backlight + auto-brightness).
  8. Syncs EROFS fs_config & file_contexts cleanly for mkfs.erofs repacking.
"""

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from patch_libutils_epoll import patch_libutils
from patch_surfaceflinger_hwc import patch_surfaceflinger


def log(msg: str) -> None:
    print(f"[port_nothingos5] {msg}", flush=True)


def load_lines(path: Path) -> list[str]:
    if not path.exists():
        return []
    return path.read_text(encoding="utf-8", errors="replace").splitlines()


def write_lines(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def comment_props(prop_path: Path, patterns: list[str]) -> int:
    if not prop_path.exists():
        return 0
    lines = load_lines(prop_path)
    out = []
    changed = 0
    compiled = [re.compile(rf"^\s*({p})\s*=") for p in patterns]
    for line in lines:
        if any(rx.match(line) for rx in compiled):
            out.append(f"# [X6833B-port] {line}")
            changed += 1
        else:
            out.append(line)
    if changed:
        write_lines(prop_path, out)
    return changed


def set_props(prop_path: Path, updates: dict[str, str]) -> int:
    if not prop_path.exists():
        prop_path.parent.mkdir(parents=True, exist_ok=True)
        lines = []
    else:
        lines = load_lines(prop_path)
    seen = set()
    out = []
    for line in lines:
        m = re.match(r"^\s*([^#=\s]+)\s*=", line)
        if m and m.group(1) in updates:
            k = m.group(1)
            out.append(f"{k}={updates[k]}")
            seen.add(k)
        else:
            out.append(line)
    missing = [f"{k}={v}" for k, v in updates.items() if k not in seen]
    if missing:
        out.append("")
        out.append("# Added by Nothing OS 5.0 X6833B port pipeline")
        out.extend(missing)
    write_lines(prop_path, out)
    return len(updates)


def apply_debloat(work_dir: Path, debloat_file: Path, stats: dict) -> None:
    if not debloat_file.exists():
        return
    removed = 0
    bytes_freed = 0
    for raw in load_lines(debloat_file):
        pat = raw.strip()
        if not pat or pat.startswith("#"):
            continue
        for m in glob.glob(str(work_dir / pat)):
            p = Path(m)
            if not (p.exists() or p.is_symlink()):
                continue
            if p.is_dir() and not p.is_symlink():
                for sub in p.rglob("*"):
                    if sub.is_file() and not sub.is_symlink():
                        bytes_freed += sub.stat().st_size
                shutil.rmtree(p)
            else:
                if p.is_file() and not p.is_symlink():
                    bytes_freed += p.stat().st_size
                p.unlink()
            removed += 1
    log(f"Debloat removed {removed} hardware-conflict targets ({bytes_freed / 1048576:.1f} MiB)")
    stats["debloat_removed"] = removed
    stats["debloat_freed_mib"] = round(bytes_freed / 1048576, 1)


def patch_props(work_dir: Path, stats: dict, *, performance_build: bool = True) -> None:
    sys_prop = work_dir / "system" / "system" / "build.prop"
    prod_prop = work_dir / "product" / "etc" / "build.prop"
    sext_prop = work_dir / "system_ext" / "etc" / "build.prop"

    drop_patterns = [
        r"ro\.vendor\.radio\.5g",
        r"persist\.vendor\.vonr_setting_support",
        r"vendor\.zram\.disable",
        r"ro\.display\.udfps\..*",
        r"persist\.vendor\.mdlog\.need_dump",
        r"persist\.vendor\.MB\.wifisalog",
        r"tango\.enabled",
        r"tango\.debug",
    ]
    c_total = comment_props(sys_prop, drop_patterns) + comment_props(prod_prop, drop_patterns) + comment_props(sext_prop, drop_patterns)

    sys_updates = {
        "ro.product.system.brand": "Infinix",
        "ro.product.system.manufacturer": "INFINIX",
        "ro.product.system.device": "Infinix-X6833B",
        "ro.product.system.model": "Infinix NOTE 30",
        "ro.product.system.name": "X6833B-GL",
        "ro.sf.lcd_density": "460",
        "ro.treble.enabled": "true",
        "ro.adb.secure": "0",
        "ro.debuggable": "0" if performance_build else "1",
        "ro.secure": "1",
        "persist.sys.usb.config": "mtp,adb",
        "ro.control_privapp_permissions": "log",
        "ro.vndk.version": "31",
        "ro.product.vndk.version": "31",
        # Nothing OS 5.0 (Pacman C5.0) is 64-bit-only (no 32-bit linker or init.zygote64_32.rc).
        # Lock global ABI list + zygote64 before /vendor/build.prop is parsed so init neither
        # inherits armeabi-v7a (which triggers boringssl_self_test32_vendor -> ENOENT) nor
        # ro.zygote=zygote64_32 (whose init.zygote64_32.rc does not exist on Pacman).
        "ro.product.cpu.abilist": "arm64-v8a",
        "ro.product.cpu.abilist32": "",
        "ro.product.cpu.abilist64": "arm64-v8a",
        "ro.zygote": "zygote64",
        "ro.vendor.transsion.backlight_hal.optimization": "1",
        # Mali-G57 MC2 native Skia Vulkan HWUI + SkiaGL RenderEngine with single-pass Kawase blur
        "ro.hwui.use_vulkan": "true",
        "debug.hwui.renderer": "skiavk",
        "debug.renderengine.backend": "skiagl",
        "debug.renderengine.blur_algorithm": "kawase",
        # Champion Helio G99 120Hz SurfaceFlinger pacing + 2ms HWC min duration
        "vendor.debug.sf.hwc.min.duration": "2000000",
        "debug.sf.high_fps.hwc.min.duration": "2000000",
        "debug.sf.hwc.min.duration": "2000000",
        "debug.sf.late.app.duration": "11100000",
        "debug.sf.late.sf.duration": "13800000",
        "debug.sf.early.app.duration": "11100000",
        "debug.sf.early.sf.duration": "15600000",
        "debug.sf.earlyGl.app.duration": "11100000",
        "debug.sf.earlyGl.sf.duration": "16600000",
        "debug.sf.high_fps.early.app.duration": "11100000",
        "debug.sf.high_fps.early.sf.duration": "15600000",
        "debug.sf.high_fps.earlyGl.app.duration": "11100000",
        "debug.sf.high_fps.earlyGl.sf.duration": "16600000",
        "debug.sf.high_fps.late.app.duration": "11100000",
        "debug.sf.high_fps.late.sf.duration": "13800000",
        "debug.sf.default_idle_timer_ms": "1100",
        "debug.sf.set_idle_timer_ms": "1100",
        "debug.sf.enable_gl_backpressure": "0",
        "debug.hwui.initialize_gl_always": "1",
        "ro.surface_flinger.max_frame_buffer_acquired_buffers": "4",
        "ro.surface_flinger.has_wide_color_display": "false",
        "ro.surface_flinger.enable_frame_rate_override": "false",
        "ro.surface_flinger.supports_background_blur": "1",
        "ro.surface_flinger.uclamp.min": "350",
        "ro.surface_flinger.set_touch_timer_ms": "1100",
        "ro.surface_flinger.game_default_frame_rate_override": "120",
        "vendor.debug.sf.cpupolicy": "0",
        # LMK PSI responsiveness
        "ro.lmk.psi_complete_stall_ms": "50",
        "ro.lmk.psi_partial_stall_ms": "70",
        "ro.lmk.thrashing_limit": "30",
        "ro.lmk.thrashing_limit_decay": "2",
        "ro.lmk.swap_free_low_percentage": "30",
        "ro.lmk.swap_compression_ratio": "3",
        # USAP pool + LITTLE-core dex2oat
        "dalvik.vm.usap_pool_enabled": "true",
        "dalvik.vm.usap_pool_size_max": "3",
        "dalvik.vm.usap_pool_size_min": "1",
        "dalvik.vm.usap_refill_threshold": "1",
        "persist.device_config.runtime_native.usap_pool_enabled": "true",
        "dalvik.vm.dex2oat64.enabled": "true",
        "dalvik.vm.dex2oat-threads": "4",
        "dalvik.vm.background-dex2oat-threads": "2",
        "dalvik.vm.boot-dex2oat-threads": "4",
        "dalvik.vm.dex2oat-cpu-set": "0,1,2,3,4,5",
        "dalvik.vm.background-dex2oat-cpu-set": "0,1,2,3",
        "persist.dalvik.vm.dex2oat-threads": "4",
        "persist.vendor.mdlog.need_dump": "0",
        "persist.vendor.MB.wifisalog": "0",
        "persist.debug.perfetto.persistent_sysui_tracing_for_bugreport": "0",
        "persist.traced.enable": "0",
        "persist.debug.dalvik.vm.jdwp.enabled": "0",
    }
    set_props(sys_prop, sys_updates)

    prod_updates = {
        "ro.product.product.brand": "Infinix",
        "ro.product.product.manufacturer": "INFINIX",
        "ro.product.product.device": "Infinix-X6833B",
        "ro.product.product.model": "Infinix NOTE 30",
        "ro.sf.lcd_density": "460",
        # Priority #1 in init's property_initialize_ro_cpu_abilist() (product > odm > vendor > system)
        "ro.product.product.cpu.abilist": "arm64-v8a",
        "ro.product.product.cpu.abilist32": "",
        "ro.product.product.cpu.abilist64": "arm64-v8a",
    }
    for k, v in sys_updates.items():
        if k.startswith((
            "ro.surface_flinger.", "ro.lmk.", "ro.hwui.",
            "debug.sf.", "vendor.debug.sf.", "debug.hwui.",
            "debug.renderengine.", "dalvik.vm.",
        )) or k in {
            "persist.device_config.runtime_native.usap_pool_enabled",
            "ro.debuggable",
            "ro.vendor.transsion.backlight_hal.optimization",
        }:
            prod_updates[k] = v
    set_props(prod_prop, prod_updates)

    if sext_prop.exists():
        set_props(sext_prop, {
            "ro.product.system_ext.device": "Infinix-X6833B",
            "ro.product.system_ext.model": "Infinix NOTE 30",
        })

    stats["build_profile"] = "performance" if performance_build else "debug"
    stats["props_commented"] = c_total
    log(f"Patched build.props (commented {c_total} donor props)")


def patch_kernel510_init_shims(work_dir: Path, repo_dir: Path, stats: dict) -> None:
    rc_candidates: list[Path] = []
    for base in (work_dir / "system" / "system" / "etc" / "init", work_dir / "system_ext" / "etc" / "init"):
        if base.exists():
            for p in sorted(base.glob("*.rc")):
                if "bpf" in p.name.lower() or p.name in ("apexd.rc", "netd.rc"):
                    rc_candidates.append(p)

    patched_rcs: list[str] = []
    for rc in rc_candidates:
        txt = rc.read_text(encoding="utf-8", errors="replace")
        orig = txt
        txt = re.sub(r"^\s*reboot_on_failure\b.*$", "    # [X6833B-5.10] disabled reboot_on_failure", txt, flags=re.M)
        if "bpf" in rc.name.lower():
            txt = re.sub(r"^\s*critical\b.*$", "    # [X6833B-5.10] disabled critical", txt, flags=re.M)
            txt = re.sub(
                r"^(\s*)wait_for_prop\s+bpf\.progs_loaded\s+1\s*$",
                r"\1# [X6833B-5.10] non-blocking fallback on Linux 5.10\n\1setprop bpf.progs_loaded 1",
                txt,
                flags=re.M,
            )
        if txt != orig:
            rc.write_text(txt, encoding="utf-8")
            patched_rcs.append(rc.relative_to(work_dir).as_posix())

    init_dir = work_dir / "system" / "system" / "etc" / "init"
    rc_src = repo_dir / "patches" / "init.x6833b_nothingos5.rc"
    if rc_src.exists() and init_dir.exists():
        shutil.copy2(rc_src, init_dir / "init.x6833b_nothingos5.rc")
        patched_rcs.append("system/system/etc/init/init.x6833b_nothingos5.rc(added)")

    # X6833B's stock /vendor/build.prop forces ro.zygote=zygote64_32, while 64-bit-only
    # Nothing OS 5.0 (Pacman) only ships init.zygote64.rc (and drmserver.zygote64_32.rc points
    # to nonexistent drmserver32). Mirror the 64-bit rc files to the zygote64_32 names so
    # init.rc (`import /system/etc/init/hw/init.${ro.zygote}.rc`) starts 64-bit zygote cleanly!
    hw_init_dir = init_dir / "hw"
    for base_name in ("init", "drmserver"):
        src_64 = hw_init_dir / f"{base_name}.zygote64.rc"
        dst_64_32 = hw_init_dir / f"{base_name}.zygote64_32.rc"
        if src_64.exists():
            shutil.copy2(src_64, dst_64_32)
            patched_rcs.append(f"system/system/etc/init/hw/{base_name}.zygote64_32.rc(from_zygote64)")

    log(f"Applied Linux 5.10 init shims: {patched_rcs}")
    stats["patched_init_rcs"] = patched_rcs


def patch_vintf_vndk31(work_dir: Path, stats: dict) -> None:
    for rel in ("system_ext/etc/vintf/manifest.xml", "system/system/etc/vintf/manifest.xml"):
        manifest = work_dir / rel
        if manifest.exists():
            txt = manifest.read_text(encoding="utf-8", errors="replace")
            if "<version>31</version>" not in txt and "</manifest>" in txt:
                block = "    <vendor-ndk>\n        <version>31</version>\n    </vendor-ndk>\n</manifest>"
                manifest.write_text(txt.replace("</manifest>", block, 1), encoding="utf-8")
                log(f"Added VNDK 31 to {rel}")
                stats["vintf_vndk31_added"] = rel
                return


def patch_libutils_for_kernel510(work_dir: Path, stats: dict) -> None:
    patched: list[str] = []
    lib64 = work_dir / "system" / "system" / "lib64" / "libutils.so"
    lib32 = work_dir / "system" / "system" / "lib" / "libutils.so"
    if not lib64.exists():
        raise FileNotFoundError(f"Expected 64-bit libutils.so not found: {lib64}")
    if patch_libutils(lib64):
        patched.append("system/system/lib64/libutils.so")
    elif b"epoll_pwait2" in lib64.read_bytes():
        raise RuntimeError(f"64-bit {lib64} imports epoll_pwait2 but lacks pollOnceNs!")
    else:
        log("INFO: 64-bit libutils.so does not use epoll_pwait2; no patch required")

    if lib32.exists():
        if patch_libutils(lib32):
            patched.append("system/system/lib/libutils.so")
        elif b"epoll_pwait2" in lib32.read_bytes():
            log(f"WARN: 32-bit {lib32} references epoll_pwait2 without pollOnceNs")
    log(f"libutils.so patch result: {patched}")
    stats["libutils_patched"] = patched


def patch_surfaceflinger_for_hwc23(work_dir: Path, stats: dict) -> None:
    candidates = [
        work_dir / "system" / "system" / "lib64" / "libsurfaceflinger.so",
        work_dir / "system_ext" / "lib64" / "libsurfaceflinger.so",
    ]
    sf_lib = next((p for p in candidates if p.exists()), None)
    if sf_lib is None:
        log("WARN: libsurfaceflinger.so not found; skipping HWC 2.3 patch")
        stats["surfaceflinger_patched"] = None
        return
    if patch_surfaceflinger(sf_lib):
        rel = sf_lib.relative_to(work_dir).as_posix()
        log(f"Patched {rel} for HWC 2.3 getDisplayConnectionType")
        stats["surfaceflinger_patched"] = rel
    else:
        log(f"INFO: HidlComposer::getDisplayConnectionType not present in {sf_lib}; skipped")
        stats["surfaceflinger_patched"] = "not_needed"


def install_x6833b_overlays(work_dir: Path, repo_dir: Path, build_tools_dir: Path | None, stats: dict) -> None:
    overlays_dir = repo_dir / "overlays"
    framework_res = work_dir / "system" / "system" / "framework" / "framework-res.apk"
    out_dir = work_dir / "product" / "overlay"
    if not framework_res.exists():
        raise FileNotFoundError(f"framework-res.apk not found: {framework_res}")
    cmd = [
        sys.executable,
        str(repo_dir / "scripts" / "build_overlays.py"),
        "--overlays-dir", str(overlays_dir),
        "--framework-res", str(framework_res),
        "--out-dir", str(out_dir),
    ]
    if build_tools_dir:
        cmd.extend(["--tools-dir", str(build_tools_dir)])
    subprocess.run(cmd, check=True)
    apk = out_dir / "X6833BFrameworkResOverlay.apk"
    if not apk.exists():
        raise RuntimeError(f"Expected overlay missing: {apk}")
    log(f"Installed X6833B overlay: {apk.name}")
    stats["x6833b_overlays"] = [apk.name]


_ERE_SPECIAL = re.compile(r"([.\\+*?\[\]^$(){}|])")
_GENFSCON_RX = re.compile(r'^\s*\(genfscon\s+(\S+)\s+"?([^\s"]+)"?\s+')


def escape_fc_path(path: str) -> str:
    """Escape only POSIX ERE metacharacters for file_contexts (never '-' or '/')."""
    return _ERE_SPECIAL.sub(r"\\\1", path)


def unescape_fc_path(pat: str) -> str:
    return re.sub(r"\\(.)", r"\1", pat)


def patch_selinux_genfscon_conflicts(work_dir: Path, repo_dir: Path, stats: dict) -> None:
    """Remove genfscon rules from system/system_ext/product CILs that collide with X6833B's vendor_sepolicy.cil.

    On X6833B (stock Android 12 vendor), init invokes /system/bin/secilc to compile platform +
    system_ext + product + vendor CILs. Duplicate (genfscon <fs> <path> ...) rules (such as
    /proc/ftxxxx-debug and /proc/sys/vm/swappiness in Pacman's system_ext_sepolicy.cil) cause
    secilc exit 255 -> InitFatalReboot at 3.4s.
    """
    vendor_table = repo_dir / "config" / "x6833b_vendor_genfscon.txt"
    if not vendor_table.exists():
        log(f"WARN: {vendor_table} not found; skipping genfscon conflict cleanup")
        return

    vendor_keys: set[tuple[str, str]] = set()
    for ln in load_lines(vendor_table):
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split(None, 1)
        if len(parts) == 2:
            vendor_keys.add((parts[0], parts[1]))

    cil_candidates = [
        work_dir / "system_ext" / "etc" / "selinux" / "system_ext_sepolicy.cil",
        work_dir / "product" / "etc" / "selinux" / "product_sepolicy.cil",
        work_dir / "system" / "system" / "etc" / "selinux" / "plat_sepolicy.cil",
    ]
    plat_selinux_dir = work_dir / "system" / "system" / "etc" / "selinux"
    if plat_selinux_dir.exists():
        cil_candidates.extend(sorted(plat_selinux_dir.glob("plat_sepolicy_genfs_*.cil")))

    removed_entries: list[str] = []
    for cil in cil_candidates:
        if not cil.exists():
            continue
        lines = load_lines(cil)
        kept: list[str] = []
        file_removed = 0
        for ln in lines:
            m = _GENFSCON_RX.match(ln)
            if m and (m.group(1), m.group(2)) in vendor_keys:
                removed_entries.append(f"{cil.relative_to(work_dir).as_posix()}:{m.group(1)}:{m.group(2)}")
                file_removed += 1
                continue
            kept.append(ln)
        if file_removed:
            write_lines(cil, kept)
            log(f"Stripped {file_removed} vendor-conflicting genfscon rule(s) from {cil.relative_to(work_dir).as_posix()}")

    stats["selinux_genfscon_conflicts_removed"] = removed_entries


def sync_erofs_configs(work_dir: Path, part: str) -> tuple[Path, Path]:
    cfg_dir = work_dir / "config"
    fs_cfg = cfg_dir / f"{part}_fs_config"
    fc_cfg = cfg_dir / f"{part}_file_contexts"
    part_dir = work_dir / part

    existing_fs: dict[str, str] = {}
    for ln in load_lines(fs_cfg):
        s = ln.strip()
        if s:
            existing_fs[s.split()[0]] = s

    existing_fc = load_lines(fc_cfg)
    fc_exact: set[str] = set()
    fc_unescaped: set[str] = set()
    for ln in existing_fc:
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        pat = s.split()[0]
        fc_exact.add(pat)
        fc_unescaped.add(unescape_fc_path(pat))

    walk_entries: list[tuple[str, Path]] = []
    for root, dirs, files in os.walk(part_dir, followlinks=False):
        dirs.sort()
        files.sort()
        rel_root = Path(root).relative_to(part_dir)
        for name in dirs + files:
            rel = (rel_root / name).as_posix()
            walk_entries.append((rel, Path(root) / name))

    sample_rels = [rel for rel, _ in walk_entries[:200]]
    fs_templates = [
        ("slash_rel", lambda r: f"/{r}"),
        ("slash_part_rel", lambda r: f"/{part}/{r}"),
        ("bare_rel", lambda r: r),
        ("bare_part_rel", lambda r: f"{part}/{r}"),
    ]
    fs_scores = {name: sum(1 for r in sample_rels if fn(r) in existing_fs) for name, fn in fs_templates}
    best_fs_name, best_fs_fn = max(fs_templates, key=lambda kv: fs_scores[kv[0]])

    fc_templates = [
        ("slash_rel", lambda r: f"/{r}"),
        ("slash_part_rel", lambda r: f"/{part}/{r}"),
    ]
    fc_scores = {name: sum(1 for r in sample_rels if fn(r) in fc_unescaped) for name, fn in fc_templates}
    best_fc_name, best_fc_fn = max(fc_templates, key=lambda kv: fc_scores[kv[0]])

    mount_point = f"/{part}" if "part_rel" in best_fs_name else "/"
    mkfs_opts_file = cfg_dir / f"{part}_mkfs_options"
    if mkfs_opts_file.exists():
        m = re.search(r"--mount-point[=\s]+(\S+)", mkfs_opts_file.read_text(encoding="utf-8", errors="replace"))
        if m:
            mount_point = m.group(1).strip('"\'')
    elif (cfg_dir / f"{part}_mount_point").exists():
        mp_txt = (cfg_dir / f"{part}_mount_point").read_text(encoding="utf-8").strip()
        if mp_txt:
            mount_point = mp_txt
    (cfg_dir / f"{part}_mount_point").write_text(mount_point + "\n", encoding="utf-8")

    new_fs_lines: list[str] = []
    seen_keys: set[str] = set()
    for hk in ("/", "/lost+found", part, f"/{part}", f"{part}/lost+found", f"/{part}/lost+found"):
        if hk in existing_fs and hk not in seen_keys:
            new_fs_lines.append(existing_fs[hk])
            seen_keys.add(hk)
    if not new_fs_lines:
        new_fs_lines.append(f"{mount_point} 0 0 0755")

    matched_fs = 0
    added_fs = 0
    added_fc = 0
    for rel, full in walk_entries:
        fs_key = best_fs_fn(rel)
        if fs_key in existing_fs:
            new_fs_lines.append(existing_fs[fs_key])
            matched_fs += 1
        else:
            if full.is_symlink():
                uid_gid_mode = "0 0 0644"
            elif full.is_dir():
                uid_gid_mode = "0 2000 0755" if rel.endswith("/bin") or rel == "bin" else "0 0 0755"
            elif "/bin/" in f"/{rel}" or rel.endswith(".sh"):
                uid_gid_mode = "0 2000 0755"
            else:
                uid_gid_mode = "0 0 0644"
            new_fs_lines.append(f"{fs_key} {uid_gid_mode}")
            added_fs += 1

        fc_raw = best_fc_fn(rel)
        if fc_raw not in fc_unescaped:
            fc_pat = "/" + escape_fc_path(fc_raw.lstrip("/"))
            if fc_pat not in fc_exact:
                if part == "system" and "/" not in rel:
                    ctx = "u:object_r:rootfs:s0"
                elif "/lib/" in f"/{rel}" or "/lib64/" in f"/{rel}":
                    ctx = "u:object_r:system_lib_file:s0"
                else:
                    ctx = "u:object_r:system_file:s0"
                existing_fc.append(f"{fc_pat} {ctx}")
                fc_exact.add(fc_pat)
                fc_unescaped.add(fc_raw)
                added_fc += 1

    total_entries = len(walk_entries)
    hit_pct = (100.0 * matched_fs / total_entries) if total_entries else 100.0
    log(
        f"Synced {part} EROFS configs: preserved {matched_fs}/{total_entries} ({hit_pct:.1f}%), "
        f"+{added_fs} fs_config, +{added_fc} file_contexts, mp={mount_point}"
    )
    if existing_fs and total_entries >= 50 and hit_pct < 80.0:
        raise RuntimeError(f"fs_config match rate for {part} is only {hit_pct:.1f}%! Refusing to pack.")

    write_lines(fs_cfg, new_fs_lines)
    write_lines(fc_cfg, existing_fc)
    return fs_cfg, fc_cfg


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work-dir", required=True, type=Path)
    ap.add_argument("--repo-dir", required=True, type=Path)
    ap.add_argument("--build-tools-dir", type=Path, default=None)
    ap.add_argument("--skip-debloat", action="store_true")
    ap.add_argument("--performance-build", action="store_true")
    args = ap.parse_args()

    stats: dict = {"target": "Infinix-X6833B", "donor": "Pacman_C5.0-261112-1938"}
    if not args.skip_debloat:
        apply_debloat(args.work_dir, args.repo_dir / "config" / "debloat.txt", stats)
    patch_props(args.work_dir, stats, performance_build=args.performance_build)
    patch_kernel510_init_shims(args.work_dir, args.repo_dir, stats)
    patch_selinux_genfscon_conflicts(args.work_dir, args.repo_dir, stats)
    patch_vintf_vndk31(args.work_dir, stats)
    patch_libutils_for_kernel510(args.work_dir, stats)
    patch_surfaceflinger_for_hwc23(args.work_dir, stats)
    install_x6833b_overlays(args.work_dir, args.repo_dir, args.build_tools_dir, stats)

    for part in ("system", "product", "system_ext"):
        if (args.work_dir / part).exists():
            sync_erofs_configs(args.work_dir, part)

    report_path = args.work_dir / "port_report.json"
    report_path.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    log(f"Porting step completed cleanly -> {report_path}")


if __name__ == "__main__":
    main()
