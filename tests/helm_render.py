"""Render the chart with synthetic inputs; the library chart is pulled from the registry without credentials."""
import atexit
from functools import lru_cache
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import yaml

CHART = Path(__file__).resolve().parents[1] / 'deploy' / 'charts' / 'pg-bouncer'
HELM = os.environ.get('HELM_BIN', 'helm')


@lru_cache(maxsize=None)
def _packaged_chart():
    """A temporary copy of the chart with its dependencies."""
    tmp = tempfile.TemporaryDirectory(prefix='chart-render-')
    atexit.register(tmp.cleanup)
    path = Path(tmp.name) / CHART.name
    shutil.copytree(CHART, path, ignore=shutil.ignore_patterns('*.tgz'))
    subprocess.run([HELM, 'dependency', 'build', str(path), '--skip-refresh'], check=True, capture_output=True, text=True)
    return path


def render(values):
    result = subprocess.run([HELM, 'template', 'test', str(_packaged_chart()), '--namespace', 'test', '-f', '-'],
                            input=yaml.safe_dump(values), capture_output=True, text=True)
    if result.returncode:
        raise AssertionError(result.stderr)
    return [obj for obj in yaml.safe_load_all(result.stdout) if obj]


def object_by_name(objects, kind, name):
    matching = [obj for obj in objects if obj['kind'] == kind and obj['metadata']['name'] == name]
    if len(matching) != 1:
        raise AssertionError(f'Expected one {kind}/{name}, found {len(matching)}')
    return matching[0]
