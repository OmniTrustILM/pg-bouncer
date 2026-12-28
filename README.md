# pg-bouncer

> This repository is part of the open source project ILM. You can find more information about the project at the [ILM](https://github.com/OmniTrustILM/ilm) repository, including the contribution guide.

This repository holds `pg-bouncer`, the [Helm](https://helm.sh/) chart of [PgBouncer](https://www.pgbouncer.org/), the optional connection pooler between the ILM platform and PostgreSQL. The chart is part of the umbrella chart [`ilm`](https://github.com/OmniTrustILM/helm-charts/tree/main/charts/ilm) and can also be installed alone.

The [README of the chart](deploy/charts/pg-bouncer/README.md) describes its installation and its parameters. The chart uses the image `hub.omnitrustregistry.com/ilm/pgbouncer`.

## Test

The render tests need Helm and Python:

```bash
python3 -m pip install -r tests/requirements.txt
python3 -m unittest discover -s tests -v
```

## Release

A push to `main` that changes the chart publishes its `-develop` version to `oci://hub.omnitrustregistry.com/ilm-helm`. To release:

1. Open a pull request from a branch whose name starts with `release` that sets the release version in `deploy/charts/pg-bouncer/Chart.yaml`. When the image changed, the version is the plain `appVersion`, for example `1.26.2-p0`. When only the chart changed, remove `-develop` and keep the counter, for example `1.26.2-p0-1`.
2. Tag the merged commit with exactly that version. The tag run publishes the chart and signs it with cosign.
3. Set the next `-develop` version with the next change of the chart.

The charts are released in this order, each only when it changed:

1. `chart-lib` in [helm-common](https://github.com/OmniTrustILM/helm-common)
2. `pg-bouncer` in this repository
3. the umbrella chart `ilm` in [helm-charts](https://github.com/OmniTrustILM/helm-charts)

## License

[Apache License 2.0](LICENSE.md)
