"""The settings of PgBouncer that the services of the platform need to share its server connections."""
import configparser
import unittest

from helm_render import object_by_name, render


class ConfigTest(unittest.TestCase):
    def test_a_connection_is_reset_after_each_transaction(self):
        config = configparser.ConfigParser()
        config.read_string(object_by_name(render({}), 'ConfigMap', 'pg-bouncer-configmap')['data']['pgbouncer.ini'])
        settings = config['pgbouncer']
        self.assertEqual('transaction', settings['pool_mode'])
        self.assertEqual('DISCARD ALL', settings['server_reset_query'])
        self.assertEqual('1', settings['server_reset_query_always'])


if __name__ == '__main__':
    unittest.main()
