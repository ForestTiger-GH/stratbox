"""Contract checks use a consumer with no knowledge of the package layout."""
import unittest

from stratbox import extensions as api


class HostContract(unittest.TestCase):
    def test_requirements(self):
        self.assertEqual(api.require_interface(2, ("directory", "history", "binding")), 2)
        for version, features in [(1, ()), (True, ()), (2, ("unknown",))]:
            with self.assertRaises(RuntimeError):
                api.require_interface(version, features)

    def test_complete_export_table(self):
        for name in api.__all__:
            with self.subTest(name=name):
                self.assertIsNotNone(getattr(api, name))
        self.assertTrue(callable(api.DataSpace.saved_runs))
        self.assertTrue(callable(api.install_location_resolver))
        with self.assertRaises(AttributeError):
            getattr(api, "unknown")

    def test_public_consumer(self):
        endpoint = api.HttpsEndpoint("example.org", "/")
        self.assertEqual(endpoint.host, "example.org")
        self.assertEqual(api.visible("records/items.csv"), "records/items.csv")
        self.assertEqual(api.ByteIdentity.of(b"sample"), api.ByteIdentity.of(b"sample"))

    def test_hidden_input_preserves_whitespace_and_can_be_closed(self):
        from unittest.mock import patch
        provider = api.PromptSecretProvider()
        with patch("getpass.getpass", return_value=" value ") as prompt:
            self.assertEqual(provider.get_secret("test"), " value ")
            self.assertEqual(provider.get_secret("test"), " value ")
            prompt.assert_called_once()
            provider.close()
            with self.assertRaises(RuntimeError):
                provider.get_secret("test")
