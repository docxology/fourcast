"""The built-in show remains usable without a native plugin or live data."""
from contextlib import redirect_stderr
from http.client import HTTPConnection
from io import BytesIO, StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from PIL import Image

from fourcast import __main__ as cli
from fourcast.console import Console
from fourcast.kits import SOLAR, EXAMPLES, example_path, solar_kit
from fourcast.launch import load_plan
from fourcast.rehearsal import Rehearsal
from fourcast.server import Server


class SolarShow(unittest.TestCase):
    def test_catalog_resolves_without_private_bindings(self):
        show = Rehearsal()
        for name in EXAMPLES:
            launch = load_plan(example_path(name))
            self.assertIsNone(launch["binding"])
            for segment in launch["bundle"]["segments"]:
                self.assertIn(segment["role"], show.layers)
        with self.assertRaises(ValueError):
            example_path("other")

    def test_kit_files_are_the_measured_show(self):
        with ZipFile(BytesIO(solar_kit())) as bundle:
            self.assertIsNone(bundle.testzip())
            self.assertEqual(len(bundle.namelist()), 9)
            self.assertEqual(bundle.read("SynthOBS/synthobs.json"), example_path("synthobs").read_bytes())
            rows = json.loads(bundle.read("SynthOBS/measurements.json"))
            self.assertEqual(len(rows), 61)
            self.assertEqual(rows[-1]["proton_speed"], 416.7)
            for name in [*SOLAR.values(), "lower.png"]:
                with Image.open(BytesIO(bundle.read("SynthOBS/" + name))) as art:
                    self.assertEqual(art.size, (1920, 1080))
                    if name.endswith("png"):
                        self.assertEqual(art.getchannel("A").getextrema(), (0, 255))
            self.assertIn(b"MIT License", bundle.read("SynthOBS/LICENSE-SynthOBS.txt"))

    def test_export_preserves_existing_files_and_never_connects(self):
        with TemporaryDirectory() as folder, patch.object(cli, "Link") as link, patch.object(cli, "Server") as server:
            dest = Path(folder) / "Solar.zip"
            with patch("sys.argv", ["fourcast", "--export-synthobs", str(dest)]):
                cli.main()
                self.assertEqual(dest.read_bytes(), solar_kit())
                dest.write_bytes(b"operator copy")
                with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
                    cli.main()
                self.assertEqual(dest.read_bytes(), b"operator copy")
            link.assert_not_called()
            server.assert_not_called()

    def test_download_has_no_session_state(self):
        show = Rehearsal()
        with Server(Console(show, mode="rehearsal")) as server:
            thread = Thread(target=server.serve_forever, args=(0.01,), daemon=True)
            thread.start()
            try:
                for path, status in [("/kits/synthobs.zip", 200), ("/kits/other.zip", 404)]:
                    client = HTTPConnection(*server.server_address, timeout=3)
                    try:
                        client.request("GET", path)
                        response = client.getresponse()
                        payload = response.read()
                        self.assertEqual(status, response.status)
                        if status == 200:
                            self.assertEqual(payload, solar_kit())
                            self.assertNotIn(server.token.encode(), payload)
                    finally:
                        client.close()
            finally:
                server.shutdown()
                thread.join(2)
        self.assertEqual(show.program, "Opening")
