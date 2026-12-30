# pg-bouncer

> This repository is part of the open source project ILM. You can find more information about the project at the [ILM](https://github.com/OmniTrustILM/ilm) repository, including the contribution guide.

This repository holds the container image and the [Helm](https://helm.sh/) chart `pg-bouncer` of [PgBouncer](https://www.pgbouncer.org/), the optional connection pooler between the ILM platform and PostgreSQL. The chart is part of the umbrella chart [`ilm`](https://github.com/OmniTrustILM/helm-charts/tree/main/charts/ilm) and can also be installed alone.

The [README of the chart](deploy/charts/pg-bouncer/README.md) describes its installation and its parameters.

## Container image

The [Dockerfile](Dockerfile) takes the image `edoburu/pgbouncer` from Docker Hub and upgrades its operating system packages. The result is published for `linux/amd64` and `linux/arm64` as `hub.omnitrustregistry.com/ilm/pgbouncer` and signed with cosign. The chart installs this image.

| Tag | Published by | Content |
|---|---|---|
| `X.Y.Z-pB` | repository tag | the first build of the upstream version `X.Y.Z-pB` |
| `X.Y.Z-pB-N` | repository tag | a later build of the same upstream version, for fixed packages or a change of the chart |
| `latest` | repository tag | the newest release |
| `develop-latest`, `develop-<commit>` | push to `main` | a development build |

The tags have no `v` prefix, unlike those of the base image. The images `v1.26.2-p0` and older were published before this rule and keep their tags.

## Test

The render tests need Helm and Python:

```bash
python3 -m pip install -r tests/requirements.txt
python3 -m unittest discover -s tests -v
```

## Release

A push to `main` publishes a development image, and when the chart changed also its `-develop` version to `oci://hub.omnitrustregistry.com/ilm-helm`. A repository tag publishes the image and the chart with the same version, also when only one of them changed. To release:

1. Choose the version. For a new upstream version it is that version, for example `1.27.0-p0`. For a rebuild with fixed packages, or a change of the chart, it is the upstream version with the next counter, for example `1.26.2-p0-1`.
2. Open a pull request from a branch whose name starts with `release`. Set `version` in `deploy/charts/pg-bouncer/Chart.yaml`, `image.tag` in `values.yaml` and the `image.tag` row in the README of the chart to that version. Set `appVersion` to the upstream version, without the counter.
3. Tag the merged commit with exactly that version. The tag run first checks the versions and stops when the commit is not on `main`, when `image.digest` is set, when the image tag exists or when the chart did not change since the previous tag. Then it publishes and signs the image, and after it the chart.
4. Check that the workflow `Publish Docker image` passed. A critical or high vulnerability that has a fix stops the release of both. When the run fails after the image was published, use `Re-run failed jobs` within one day: a run of all jobs stops because the image tag exists. Later, or when a newer version is already released, release the next version instead, because a re-run moves `latest` back.
5. Set the next `-develop` version with the next change of the chart.

The charts are released in this order, each only when it changed:

1. `chart-lib` in [helm-common](https://github.com/OmniTrustILM/helm-common)
2. `pg-bouncer` in this repository
3. the umbrella chart `ilm` in [helm-charts](https://github.com/OmniTrustILM/helm-charts)

## License

[Apache License 2.0](LICENSE.md)
