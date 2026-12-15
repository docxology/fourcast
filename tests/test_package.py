"""Distribution tests. All interactions stay in memory or on loopback."""
from pathlib import Path
import json
import unittest
from unittest.mock import patch

from fourcast import __main__ as cli
from fourcast import server
from fourcast.obs import validate_config, encoded_hash
from fourcast.crop import crop_for_rect


class PackageTests(unittest.TestCase):
    def test_every_static_resource_is_packaged_and_explicitly_served(self):
        static = Path(server.__file__).parent / "static"
        names = {path.relative_to(static).as_posix() for path in static.rglob("*") if path.is_file()}
        self.assertEqual(names, {name for name, _ in server.ASSETS.values()})
        self.assertEqual(server.ASSETS["/"][0], "index.html")
        examples = [name for name in names if name.startswith("examples/")]
        self.assertEqual(set(examples), {f"examples/{key}.json" for key in server.EXAMPLES})
        for example in examples:
            self.assertEqual(json.loads((static / example).read_bytes())["version"], 1)

    def test_credential_validation_is_local(self):
        self.assertEqual(validate_config({"server_password": "fixture"})[0], 4455)
        for bad in [None, [], {}, {"server_password": ""}, {"server_password":"fixture","server_port": True}]:
            with self.assertRaises(ValueError):
                validate_config(bad)
        self.assertEqual(encoded_hash("abc"), "ungWv48Bz+pBQUDeXa4iI7ADYaOWF3qctBD/YfIAFa0=")

    def test_native_crop_edges(self):
        self.assertEqual(crop_for_rect(100, 80, [1, 3, 99, 73]),
                         dict(cropLeft=1, cropTop=3, cropRight=1, cropBottom=7))
        for rect in ([0, 0, 101, 80], [-1, 0, 99, 80], [1, True, 2, 4]):
            with self.assertRaises(ValueError):
                crop_for_rect(100, 80, rect)

    def test_cli_requires_control_for_outputs(self):
        with patch.object(cli, "Link") as link, patch("sys.stderr"):
            for mode in ("rehearsal", "monitor"):
                with patch("sys.argv", ["fourcast", "--mode", mode, "--outputs"]), self.assertRaises(SystemExit):
                    cli.main()
            link.assert_not_called()
