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
        prod_txt = (self.work / "product" / "etc" / "build.prop").read_text(encoding="utf-8")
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
        port.patch_kernel510_init_shims(self.work, REPO_DIR, stats)
        self.assertTrue((self.work / "system" / "system" / "etc" / "init" / "init.x6833b_nothingos5.rc").exists())
        bpf_txt = (self.work / "system" / "system" / "etc" / "init" / "netbpfload.rc").read_text()
        self.assertIn("setprop bpf.progs_loaded 1", bpf_txt)

        rc_bytes = (REPO_DIR / "patches" / "init.x6833b_nothingos5.rc").read_bytes()
        self.assertNotIn(b"\r\n", rc_bytes)
        self.assertIn(b"write /sys/block/sda/queue/scheduler none", rc_bytes)
        self.assertNotIn(b"latch_unsignaled 1", rc_bytes)


if __name__ == "__main__":
    unittest.main()
