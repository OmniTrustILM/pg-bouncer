"""Render the chart with an existing Secret for the user list; no cluster access is required."""
import unittest

from helm_render import object_by_name, render


class ExistingSecretTest(unittest.TestCase):
    def test_chart_managed_secret_name_is_refused(self):
        # Reusing the generated name would remove that Secret during an upgrade.
        with self.assertRaisesRegex(AssertionError, 'chart-managed'):
            render({'database': {'existingSecret': 'pg-bouncer-secret'}})

    def test_existing_secret_replaces_the_generated_one(self):
        objects = render({'database': {'existingSecret': 'external-pgbouncer-users'}})
        self.assertFalse([obj for obj in objects if obj['kind'] == 'Secret'
                          and obj['metadata']['name'] == 'pg-bouncer-secret'])
        template = object_by_name(objects, 'Deployment', 'pg-bouncer-deployment')['spec']['template']
        sources = template['spec']['volumes'][0]['projected']['sources']
        self.assertEqual(sources[1]['secret'], {'name': 'external-pgbouncer-users',
                                                'items': [{'key': 'userlist.txt', 'path': 'userlist.txt'}]})
        annotations = template['metadata']['annotations']
        self.assertNotIn('checksum/secret', annotations)
        self.assertIn('checksum/config', annotations)


if __name__ == '__main__':
    unittest.main()
