"""The test-connection pod must not be selected by a Service of its release."""
import unittest

from helm_render import render


class TestPodTest(unittest.TestCase):
    def test_no_service_selects_the_test_pod(self):
        objects = render({})
        pods = [obj for obj in objects if obj['kind'] == 'Pod'
                and obj['metadata'].get('annotations', {}).get('helm.sh/hook') == 'test']
        selectors = [obj['spec']['selector'] for obj in objects
                     if obj['kind'] == 'Service' and obj['spec'].get('selector')]
        self.assertTrue(pods)
        self.assertTrue(selectors)
        for pod in pods:
            for selector in selectors:
                self.assertFalse(selector.items() <= pod['metadata']['labels'].items(), selector)


if __name__ == '__main__':
    unittest.main()
