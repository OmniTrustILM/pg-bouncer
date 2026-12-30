"""The check of a release tag, against a repository and a registry that exist only here."""
import os
import pathlib
import subprocess
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).parents[1] / '.github/scripts/check-tag.sh'
DOCKER = '''#!/bin/sh
case "$4" in
  *:1.2.3-7) echo "Name: $4" ;;
  *:1.2.3-8) echo "ERROR: connection refused"; exit 1 ;;
  *:1.2.3-9) echo "ERROR: docker-credential-helper: executable file not found"; exit 1 ;;
  *) echo "ERROR: $4: not found"; exit 1 ;;
esac
'''


class CheckTagTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = pathlib.Path(directory.name)
        self.write('bin/docker', DOCKER)
        (self.root / 'bin/docker').chmod(0o755)
        self.git('init', '-q')
        self.commit('1.2.2')
        self.git('tag', '1.2.2')

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def git(self, *arguments):
        subprocess.run(['git', '-c', 'user.name=test', '-c', 'user.email=test@example.com',
                        '-c', 'commit.gpgsign=false', '-c', 'tag.gpgsign=false', *arguments],
                       cwd=self.root, check=True)

    def commit(self, version, app_version='1.2.3', image_tag=None, base='v1.2.3', digest='', merged=True):
        self.write('Dockerfile', f'FROM example/image:{base}\n')
        self.write('deploy/charts/example/Chart.yaml', f'version: {version}\nappVersion: {app_version}\n')
        self.write('deploy/charts/example/values.yaml', f'image:\n  tag: {image_tag or version}\n  digest: "{digest}"\n')
        self.git('add', '.')
        self.git('commit', '-q', '--allow-empty', '-m', version)
        if merged:
            self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')

    def check(self, tag):
        environment = {**os.environ, 'GITHUB_REF_NAME': tag,
                       'PATH': f'{self.root / "bin"}{os.pathsep}{os.environ["PATH"]}'}
        return subprocess.run([SCRIPT, 'example'], cwd=self.root, env=environment, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    def assert_refused(self, tag, message):
        result = self.check(tag)
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn(message, result.stdout)

    def test_accepts_the_upstream_version_and_a_later_build(self):
        for version in ('1.2.3', '1.2.3-1', '1.2.3-12'):
            with self.subTest(version):
                self.commit(version)
                result = self.check(version)
                self.assertEqual(0, result.returncode, result.stdout)

    def test_refuses_a_tag_that_differs_from_the_chart(self):
        self.commit('1.2.3-1')
        self.assert_refused('1.2.3-2', 'must equal the chart version')
        self.commit('1.2.3-1', image_tag='1.2.3')
        self.assert_refused('1.2.3-1', 'must equal the chart version')

    def test_refuses_a_commit_that_is_not_merged(self):
        self.commit('1.2.3-1', merged=False)
        self.assert_refused('1.2.3-1', 'must be merged to main')

    def test_refuses_an_image_digest(self):
        self.commit('1.2.3-1', digest='sha256:0123')
        self.assert_refused('1.2.3-1', 'digest must be empty')

    def test_refuses_another_version_of_the_base_image(self):
        self.commit('1.2.3-1', base='1.2.4')
        self.assert_refused('1.2.3-1', 'of the base image')

    def test_refuses_a_variant_of_the_base_image(self):
        for version in ('1.2.3-alpine', '1.2.3-develop'):
            with self.subTest(version):
                self.commit(version, app_version=version, base=version)
                self.assert_refused(version, 'must be a release version')

    def test_refuses_versions_outside_the_tag_scheme(self):
        for version in ('0.0.0', '1.2.3-1-develop', '1.2.3-0', '1.2.3+build', '1.2.34'):
            with self.subTest(version):
                self.commit(version)
                self.assert_refused(version, "must be '1.2.3' or '1.2.3-N'")

    def test_refuses_a_chart_that_did_not_change_since_the_previous_tag(self):
        self.commit('1.2.3-1')
        self.git('tag', 'wrong')
        self.commit('1.2.3-1')
        self.assert_refused('1.2.3-1', "since the tag 'wrong'")

    def test_refuses_an_image_that_exists_or_cannot_be_checked(self):
        self.commit('1.2.3-7')
        self.assert_refused('1.2.3-7', 'exists')
        for version in ('1.2.3-8', '1.2.3-9'):
            with self.subTest(version):
                self.commit(version)
                self.assert_refused(version, 'Cannot check')


if __name__ == '__main__':
    unittest.main()
