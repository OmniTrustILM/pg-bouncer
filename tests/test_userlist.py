"""The user list must give PgBouncer exactly the user name and the password of the values."""
import re
import unittest

from helm_render import object_by_name, render

# PgBouncer ends a quoted value at a single quotation mark, reads two as one and knows no other escape sequence.
QUOTED = r'"((?:[^"]|"")*)"'
ENTRY = re.compile(f'{QUOTED} {QUOTED}')


def credentials(values):
    secret = object_by_name(render(values), 'Secret', 'pg-bouncer-secret')
    entry = ENTRY.fullmatch(secret['stringData']['userlist.txt'].strip())
    if not entry:
        raise AssertionError('The user list is not one entry with two quoted values')
    return tuple(value.replace('""', '"') for value in entry.groups())


class UserListTest(unittest.TestCase):
    def test_special_characters_reach_pgbouncer_unchanged(self):
        for text in ('a"b', '"', 'a\\b', '\\"', 'a;b', "a'b", 'a=b#c %d', ' a ', 'žluťoučký', '{{ x }}'):
            with self.subTest(text):
                self.assertEqual((f'u{text}', text), credentials({'database': {'username': f'u{text}', 'password': text}}))

    def test_line_breaks_do_not_break_the_secret(self):
        for text in ('a\nb', 'a\r  extra: b', 'a\n'):
            with self.subTest(text):
                self.assertEqual(('user', text), credentials({'database': {'username': 'user', 'password': text}}))

    def test_global_credentials_take_precedence(self):
        values = {'global': {'database': {'username': 'global"user', 'password': 'global\\password'}},
                  'database': {'username': 'local', 'password': 'local'}}
        self.assertEqual(('global"user', 'global\\password'), credentials(values))


if __name__ == '__main__':
    unittest.main()
