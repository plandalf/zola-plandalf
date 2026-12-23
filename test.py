"""Run component tests with the release binary in ZOLA or .sandbox/zola."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
BIN = os.environ.get("ZOLA", ROOT / ".sandbox/zola")


class Components(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.site = Path(tmp.name)
        shutil.copytree(ROOT / "templates", self.site / "templates")
        (self.site / "content").mkdir()
        (self.site / "templates/index.html").write_text(
            "<body>{{ section.content | safe }}{{ <plandalf.sdk /> }}</body>"
        )

    def build(self, calls="", settings="", error=""):
        (self.site / "config.toml").write_text(
            'base_url="https://example.org"\n' + settings
        )
        (self.site / "content/_index.md").write_text("+++\n+++\n\n" + calls)
        proc = subprocess.run(
            [BIN, "build"],
            cwd=self.site,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=5,
        )
        if error:
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn(error, proc.stdout)
            return ""
        self.assertEqual(proc.returncode, 0, proc.stdout)
        return (self.site / "public/index.html").read_text()

    def test_multiple(self):
        html = self.build(
            """{{ <plandalf.buy link="https://example.org/c/course/?x=y#id" label='Buy <b> & "now"' css='a" onclick="bad' timer="spring" size="compact" frame="slideout" /> }}

{{ <plandalf.checkout link="course" mode="live" /> }}

{{ <plandalf.timer slug="spring" frame="banner" /> }}""",
            '[extra.plandalf]\nmode="test"',
        )
        self.assertEqual(html.count("plandalf-sdk.js"), 1)
        for part in [
            "admin.plandalf.dev",
            'present="course"',
            'mode="test"',
            'mode="live"',
            'mount="course"',
            'apply-promo="spring"',
            'size="compact"',
            'frame="slideout"',
            'frame="banner"',
            "Buy &lt;b&gt; &amp; &quot;now&quot;",
            "a&quot; onclick=&quot;bad",
        ]:
            self.assertIn(part, html)
        self.assertNotIn(' onclick="', html)

    def test_plain(self):
        self.assertNotIn("plandalf-sdk.js", self.build())
        self.assertIn(
            "plandalf-sdk.js",
            self.build(settings="[extra.plandalf]\nload_on_every_page=true"),
        )

    def test_invalid(self):
        for call, msg in [
            ("buy", "Checkout link"),
            ('checkout link="https://example.org/"', "Checkout link"),
            ('buy link="bad!"', "Checkout link"),
            ('buy link="ok" timer="../"', "Timer slug"),
            ('timer slug="bad<"', "Timer slug"),
            ('buy link="ok" align="bad"', "Buy button"),
            ('checkout link="x" mode="wrong"', "Checkout mode"),
        ]:
            with self.subTest(call=call):
                self.build("{{ <plandalf." + call + " /> }}", error=msg)

    def test_settings(self):
        for host in [
            "plandalf.dev",
            "x.plandalf.dev/",
            "-x.plandalf.dev",
            "x..plandalf.dev",
            "x.plandalf.dev.evil",
            "x.plandalf.dev:80",
            "",
        ]:
            with self.subTest(host=host):
                self.build(
                    settings=f'[extra.plandalf]\nhost="{host}"',
                    error="Invalid Plandalf host",
                )
        self.build(
            settings='[extra.plandalf]\nload_on_every_page="false"',
            error="Invalid Plandalf settings",
        )

    def test_removal(self):
        shutil.copy(ROOT / "removal/plandalf.html", self.site / "templates")
        self.assertNotIn("plandalf", self.build('{{ <plandalf.buy link="course" /> }}'))


if __name__ == "__main__":
    unittest.main()
