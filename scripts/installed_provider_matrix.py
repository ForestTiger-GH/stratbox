"""Verify independent provider selections against one installed distribution."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile


ADAPTER = """
from stratbox.core.runtime import CapabilityRequirement, LazyProvider, ProviderBinding, Providers

class Adapter:
    def describe_route(self, request):
        raise AssertionError("Selection attempted to describe a request.")

    def exchange(self, request, **options):
        raise AssertionError("Selection attempted a publisher request.")


def create_providers():
    return Providers(http=LazyProvider(lambda: ProviderBinding(
        "fixture", CapabilityRequirement("http", frozenset({"routed"})),
        "ready", Adapter(), scope_id="controlled")))
"""


CHECK = """
import json, sys
from pathlib import Path
runtime, site, expected, policy = sys.argv[1:]
sys.path[:0] = [runtime, site]
connections = []
def block_network(event, args):
    if event in ('socket.connect', 'socket.getaddrinfo'):
        connections.append(event)
        raise AssertionError("Unexpected network access")
sys.addaudithook(block_network)
import stratbox
from stratbox.core.runtime import ProviderScope, ProviderPolicy, RuntimeConfiguration
assert Path(stratbox.__file__).resolve().is_relative_to(Path(runtime))
try:
    with ProviderScope(RuntimeConfiguration(provider_policy=ProviderPolicy(http=policy))) as scope:
        result = scope.resolve("http").route
except Exception as error:
    result = getattr(error, 'code', None)
    if not result:
        raise
assert not connections and result == expected, (result, expected, connections)
print(json.dumps({"selection": result, "network_calls": len(connections)}))
"""


def qualify(runtime):
    outcomes = {}
    for case, count, policy, expected in (
        ('builtin', 0, 'auto', 'direct'), ('single', 1, 'routed_only', 'routed'),
        ('conflicting', 2, 'routed_only', 'provider.binding_conflict'),
        ('required_missing', 0, 'routed_only', 'provider.missing'),
    ):
        with tempfile.TemporaryDirectory() as work:
            for index in range(count):
                name = 'neutral_' + str(index)
                site = Path(work)
                (site / (name + '.py')).write_text(ADAPTER, encoding='utf-8')
                meta = site / (name + '-1.dist-info')
                meta.mkdir()
                (meta / 'METADATA').write_text(f'Name: {name}\nVersion: 1\n', encoding='utf-8')
                (meta / 'entry_points.txt').write_text(
                    f'[stratbox.runtime]\ndefault = {name}:create_providers\n', encoding='utf-8')
            result = subprocess.check_output([sys.executable, '-I', '-B', '-c', CHECK,
                                              str(runtime), work, expected, policy], cwd=work, text=True)
            outcomes[case] = json.loads(result)
    return outcomes


if __name__ == '__main__':
    print(json.dumps(qualify(Path(sys.argv[1]).resolve()), sort_keys=True))

