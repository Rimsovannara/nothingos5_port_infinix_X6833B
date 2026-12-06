import tempfile
import unittest
from pathlib import Path
import sys

REPO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_DIR / "scripts"))
import port_nothingos5 as port


class NothingOS5PortTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.work = Path(self.tmp.name)
        (self.work / "system" / "system" / "etc" / "init").mkdir(parents=True)
        (self.work / "product" / "etc").mkdir(parents=True)
        (self.work / "system_ext" / "etc" / "vintf").mkdir(parents=True)
        (self.work / "system" / "system" / "build.prop").write_text("ro.vendor.radio.5g=1\n", encoding="utf-8")
        (self.work / "product" / "etc" / "build.prop").write_text("ro.display.udfps.enable=true\n", encoding="utf-8")
        (self.work / "system_ext" / "etc" / "build.prop").write_text("ro.product.system_ext.device=Pacman\n", encoding="utf-8")
        (self.work / "system_ext" / "etc" / "vintf" / "manifest.xml").write_text(
            '<manifest version="1.0" type="framework">\n</manifest>\n', encoding="utf-8"
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_props_and_vintf(self) -> None:
        stats: dict = {}
        port.patch_props(self.work, stats, performance_build=True)
        sys_txt = (self.work / "system" / "system" / "build.prop").read_text(encoding="utf-8")
        self.assertIn("ro.product.cpu.abilist=arm64-v8a", sys_txt)
        self.assertIn("ro.product.cpu.abilist32=\n", sys_txt)
        self.assertIn("ro.product.cpu.abilist64=arm64-v8a", sys_txt)
        self.assertIn("ro.zygote=zygote64", sys_txt)
        self.assertIn("dalvik.vm.dex2oat64.enabled=true", sys_txt)
        prod_txt = (self.work / "product" / "etc" / "build.prop").read_text(encoding="utf-8")
        self.assertIn("dalvik.vm.dex2oat64.enabled=true", prod_txt)
        self.assertIn("ro.product.product.cpu.abilist=arm64-v8a", prod_txt)
        self.assertIn("ro.product.product.cpu.abilist32=\n", prod_txt)
        self.assertIn("ro.product.product.cpu.abilist64=arm64-v8a", prod_txt)
        self.assertIn("ro.hwui.use_vulkan=true", prod_txt)
        self.assertIn("debug.hwui.renderer=skiavk", prod_txt)
        self.assertIn("debug.renderengine.blur_algorithm=kawase", prod_txt)
        self.assertIn("ro.debuggable=0", prod_txt)
        self.assertIn("# [X6833B-port] ro.display.udfps.enable=true", prod_txt)

        port.patch_vintf_vndk31(self.work, stats)
        self.assertIn("<version>31</version>", (self.work / "system_ext" / "etc" / "vintf" / "manifest.xml").read_text())

    def test_kernel510_init_shims_and_rc(self) -> None:
        stats: dict = {}
        (self.work / "system" / "system" / "etc" / "init" / "netbpfload.rc").write_text(
            "service netbpfload /system/bin/netbpfload\n    critical\n    reboot_on_failure reboot\n    wait_for_prop bpf.progs_loaded 1\n",
            encoding="utf-8",
        )
        (self.work / "system" / "system" / "etc" / "init" / "netd.rc").write_text(
            "service netd1shot /system/bin/netd oneshot\n    reboot_on_failure reboot,netd1shot-fail\n",
            encoding="utf-8",
        )
        hw_dir = self.work / "system" / "system" / "etc" / "init" / "hw"
        hw_dir.mkdir(parents=True, exist_ok=True)
        (hw_dir / "init.zygote64.rc").write_text("service zygote /system/bin/app_process64\n", encoding="utf-8")
        (hw_dir / "drmserver.zygote64.rc").write_text("service drm /system/bin/drmserver64\n", encoding="utf-8")
        (hw_dir / "drmserver.zygote64_32.rc").write_text("service drm /system/bin/drmserver32\n", encoding="utf-8")
        port.patch_kernel510_init_shims(self.work, REPO_DIR, stats)
        self.assertTrue((self.work / "system" / "system" / "etc" / "init" / "init.x6833b_nothingos5.rc").exists())
        self.assertIn("app_process64", (hw_dir / "init.zygote64_32.rc").read_text())
        self.assertIn("drmserver64", (hw_dir / "drmserver.zygote64_32.rc").read_text())
        bpf_txt = (self.work / "system" / "system" / "etc" / "init" / "netbpfload.rc").read_text()
        self.assertIn("setprop bpf.progs_loaded 1", bpf_txt)
        netd_txt = (self.work / "system" / "system" / "etc" / "init" / "netd.rc").read_text()
        self.assertNotIn("reboot_on_failure reboot,netd1shot-fail", netd_txt)

        rc_bytes = (REPO_DIR / "patches" / "init.x6833b_nothingos5.rc").read_bytes()
        self.assertNotIn(b"\r\n", rc_bytes)
        self.assertIn(b"write /sys/block/sda/queue/scheduler none", rc_bytes)
        self.assertNotIn(b"latch_unsignaled 1", rc_bytes)

    def test_selinux_genfscon_dedup_and_fc_escape(self) -> None:
        cil = self.work / "system_ext" / "etc" / "selinux" / "system_ext_sepolicy.cil"
        cil.parent.mkdir(parents=True)
        cil.write_text(
            '(genfscon proc "/ftxxxx-debug" (u object_r proc_ft_debug ((s0) (s0))))\n'
            '(genfscon proc "/sys/vm/swappiness" (u object_r proc_swappiness ((s0) (s0))))\n'
            '(genfscon proc "/nt_taskinfo" (u object_r proc_meminfo ((s0) (s0))))\n',
            encoding="utf-8",
        )
        stats: dict = {}
        port.patch_selinux_genfscon_conflicts(self.work, REPO_DIR, stats)
        out = cil.read_text(encoding="utf-8")
        self.assertNotIn("/ftxxxx-debug", out)
        self.assertNotIn("/sys/vm/swappiness", out)
        self.assertIn("/nt_taskinfo", out)
        self.assertEqual(len(stats["selinux_genfscon_conflicts_removed"]), 2)
        self.assertEqual(port.escape_fc_path("priv-app/Foo.apk"), "priv-app/Foo\\.apk")


if __name__ == "__main__":
    unittest.main()
