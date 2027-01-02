# PgBouncer - ILM

> This repository is part of the commercial open-source project ILM. You can find more information about the project at [ILM](https://github.com/OmniTrustILM/ilm) repository, including the contribution guide.

This is the [Helm](https://helm.sh/) chart of the connection pooler PgBouncer. The umbrella chart [`ilm`](https://github.com/OmniTrustILM/helm-charts/tree/main/charts/ilm) installs it as the dependency `pgBouncer`: there, set the values of this chart under the key `pgBouncer` and the `global` values at the top level. The sections below install the chart alone.

## Prerequisites
- A Kubernetes version that the Kubernetes project still maintains
- Helm 3.8.0+
- A PostgreSQL version that the PostgreSQL project still supports

## Using this Chart

### Installation

**Create namespace**

We’ll need to define a Kubernetes namespace where the resources created by the Chart should be installed:
```bash
kubectl create namespace ilm
```

**Create `values.yaml`**

> **Note**
> You can also use `--set` options to apply configuration for the chart.

Copy the default `values.yaml` from the Helm chart and modify the values accordingly:
```bash
helm show values oci://hub.omnitrustregistry.com/ilm-helm/pg-bouncer --version <version> > values.yaml
```
Now edit the `values.yaml` according to your desired state. See [Configurable parameters](#configurable-parameters) for more information.

**Install**

For the basic installation, run:
```bash
helm install --namespace ilm -f values.yaml ilm-pg-bouncer oci://hub.omnitrustregistry.com/ilm-helm/pg-bouncer --version <version>
```

Replace `<version>` with a released version of the chart and always name it. Every version of this chart has a suffix, such as `1.26.2-p0`, which Helm reads as a pre-release. Without `--version`, Helm does not select one of them, and it can install a development version.

**Save your configuration**

Always make sure you save the `values.yaml` and all `--set` and `--set-file` options you used. You will need to use the same options when you upgrade to new versions with Helm. In case you are changing the configuration, save the new configuration.

### Upgrade

> **Warning**
> Be sure that you always save your previous configuration!

For upgrading the installation, update your configuration and run:
```bash
helm upgrade --namespace ilm -f values.yaml ilm-pg-bouncer oci://hub.omnitrustregistry.com/ilm-helm/pg-bouncer --version <version>
```

This chart no longer has the values `autoscaling.minReplicas`, `autoscaling.maxReplicas` and `autoscaling.targetCPUUtilizationPercentage`. Nothing read them; remove them from your `values.yaml`.

`nodeSelector`, `tolerations` and `affinity` now apply to the pod. If your `values.yaml` already has one of them, it takes effect with the upgrade.

### Uninstall

You can use the `helm uninstall` command to uninstall the application:
```bash
helm uninstall --namespace ilm ilm-pg-bouncer
```

## Configurable parameters

You can find current values in the [values.yaml](values.yaml).
You can also specify each parameter using the `--set` or `--set-file` argument to `helm install`.

### Global parameters

Global values are used to define common parameters for the chart and all its sub-charts by exactly the same name.

| Parameter                       | Default value | Description                                                           |
|---------------------------------|---------------|-----------------------------------------------------------------------|
| global.replicaCount             | `1`           | Number of replicas. The default `1` takes precedence over `replicaCount` |
| global.image.registry           | `""`          | Global docker registry name                                           |
| global.image.repository         | `""`          | Global docker image repository name                                   |
| global.image.pullSecrets        | `[]`          | Global array of secret names for image pull                           |
| global.database.host            | `""`          | Host where the database is located                                    |
| global.database.port            | `""`          | Port on which the database is listening                               |
| global.database.name            | `""`          | Database name                                                         |
| global.database.username        | `""`          | Username to access the database                                       |
| global.database.password        | `""`          | Password to access the database                                       |
| global.httpProxy                | `""`          | Proxy to be used to access external resources through http            |
| global.httpsProxy               | `""`          | Proxy to be used to access external resources through https           |
| global.noProxy                  | `""`          | Defines list of external resources that should not use proxy settings |
| global.initContainers           | `[]`          | Global init containers                                                |
| global.sidecarContainers        | `[]`          | Global sidecar containers                                             |
| global.additionalVolumes        | `[]`          | Global additional volumes                                             |
| global.additionalVolumeMounts   | `[]`          | Global additional volume mounts                                       |
| global.additionalPorts          | `[]`          | Global additional ports                                               |
| global.additionalEnv.variables  | `[]`          | Global additional environment variables                               |
| global.additionalEnv.secrets    | `[]`          | Global additional environment secrets                                 |
| global.additionalEnv.configMaps | `[]`          | Global additional environment config maps                             |

### Local parameters

The following values may be configured:

| Parameter                                      | Default value            | Description                                                                                                            |
|------------------------------------------------|--------------------------|------------------------------------------------------------------------------------------------------------------------|
| nameOverride                                   | `pg-bouncer`                             | Override for the chart name. Used as the `app.kubernetes.io/name` selector label value and as input to the fullname helper. Pinned to keep selectors stable across chart renames; changing this requires manual cleanup of existing Deployments. |
| fullnameOverride                               | `""`                                     | Override for the fully qualified app name.                                                                             |
| image.registry                                 | `hub.omnitrustregistry.com`              | Docker registry name for the image                                                                                     |
| image.repository                               | `ilm`                    | Docker image repository name                                                                                           |
| image.name                                     | `pgbouncer`              | Docker image name                                                                                                      |
| image.tag                                      | `v1.26.2-p0`             | Docker image tag                                                                                                       |
| image.digest                                   | `""`                     | Docker image digest, will override tag if specified                                                                    |
| image.pullPolicy                               | `IfNotPresent`           | Image pull policy                                                                                                      |
| image.pullSecrets                              | `[]`                     | Array of secret names for image pull                                                                                   |
| image.command                                  | `[]`                     | Override the default command                                                                                           |
| image.args                                     | `[]`                     | Override the default args                                                                                              |
| image.securityContext.runAsNonRoot             | `true`                   | Run the container as non-root user                                                                                     |
| image.securityContext.readOnlyRootFilesystem   | `true`                   | Run the container with read-only root filesystem                                                                       |
| image.securityContext.allowPrivilegeEscalation | `false`                  | Allow privilege escalation for the container                                                                           |
| image.securityContext.capabilities.drop        | `['all']`                | Drop all capabilities for the container                                                                                |
| image.resources                                | `{}`                     | The resources for the container                                                                                        |
| curl.image.*                                   | see `values.yaml`        | Image of the `helm test` Pod. Only `registry`, `repository`, `name`, `tag` and `digest` are read                       |
| podLabels                                      | `{}`                     | Labels to be added to the pod                                                                                          |
| podAnnotations                                 | `{}`                     | Annotations to be added to the pod                                                                                     |
| podSecurityContext                             | `{}`                     | Pod security context                                                                                                   |
| nodeSelector                                   | `{}`                     | Node selector of the pod                                                                                               |
| tolerations                                    | `[]`                     | Tolerations of the pod                                                                                                 |
| affinity                                       | `{}`                     | Affinity of the pod                                                                                                    |
| autoscaling.enabled                            | `false`                  | Leaves `replicas` out of the Deployment, so that an autoscaler of your own controls it. This chart does not render an autoscaler |
| replicaCount                                   | `1`                      | Number of replicas, used only when `global.replicaCount` is empty (`""`)                                                         |
| database.host                                  | `"host.docker.internal"` | Host where the database is located                                                                                     |
| database.port                                  | `5432`                   | Port on which the database is listening                                                                                |
| database.name                                  | `"ilmdb"`         | Database name                                                                                                          |
| database.username                              | `"ilmuser"`       | Username to access the database                                                                                        |
| database.password                              | `"your-strong-password"` | Password to access the database                                                                                        |
| database.authType                              | `"plain"`                | Not read by this chart. Use `section.pgbouncer.auth_type`                                                              |
| httpProxy                                      | `""`                     | Proxy to be used to access external resources through http                                                             |
| httpsProxy                                     | `""`                     | Proxy to be used to access external resources through https                                                            |
| noProxy                                        | `""`                     | Defines list of external resources that should not use proxy settings                                                  |
| service.type                                   | `"ClusterIP"`            | Type of the service that is exposed                                                                                    |
| service.port                                   | `5432`                   | Port number of the exposed service                                                                                     |
| section.pgbouncer.*                            | see `values.yaml`        | Settings of the section `[pgbouncer]` in `pgbouncer.ini`, see the [PgBouncer documentation](https://www.pgbouncer.org/config.html). `listen_port` must equal `service.port` |
| section.users                                  | not set                  | Settings of the section `[users]` in `pgbouncer.ini`                                                                   |
| serviceAccount.create                          | `true`                   | Specifies whether a service account should be created                                                                  |
| serviceAccount.annotations                     | `{}`                     | Annotations to add to the service account                                                                              |
| serviceAccount.name                            | `"pg-bouncer-sa"`        | The name of the service account to use. If not set and create is true, a name is generated using the fullname template |

#### Customization parameters

| Parameter                | Default value | Description                        |
|--------------------------|---------------|------------------------------------|
| initContainers           | `[]`          | Init containers                    |
| sidecarContainers        | `[]`          | Sidecar containers                 |
| additionalVolumes        | `[]`          | Additional volumes                 |
| additionalVolumeMounts   | `[]`          | Additional volume mounts           |
| additionalPorts          | `[]`          | Additional ports                   |
| additionalEnv.variables  | `[]`          | Additional environment variables   |
| additionalEnv.secrets    | `[]`          | Additional environment secrets     |
| additionalEnv.configMaps | `[]`          | Additional environment config maps |

#### Probes parameters

For more details about probes, see the [Kubernetes documentation](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/).

| Parameter                                  | Default value | Description                                                                        |
|--------------------------------------------|---------------|------------------------------------------------------------------------------------|
| image.probes.liveness.enabled              | `false`       | Enable/disable liveness probe                                                      |
| image.probes.liveness.custom               | `{}`          | Custom liveness probe command. When defined, it will override the default command  |
| image.probes.liveness.initialDelaySeconds  | `5`           | Initial delay seconds for liveness probe                                           |
| image.probes.liveness.timeoutSeconds       | `5`           | Timeout seconds for liveness probe                                                 |
| image.probes.liveness.periodSeconds        | `60`          | Period seconds for liveness probe                                                  |
| image.probes.liveness.successThreshold     | `1`           | Success threshold for liveness probe                                               |
| image.probes.liveness.failureThreshold     | `3`           | Failure threshold for liveness probe                                               |
| image.probes.readiness.enabled             | `true`        | Enable/disable readiness probe                                                     |
| image.probes.readiness.custom              | `{}`          | Custom readiness probe command. When defined, it will override the default command |
| image.probes.readiness.initialDelaySeconds | `5`           | Initial delay seconds for readiness probe                                          |
| image.probes.readiness.timeoutSeconds      | `5`           | Timeout seconds for readiness probe                                                |
| image.probes.readiness.periodSeconds       | `60`          | Period seconds for readiness probe                                                 |
| image.probes.readiness.successThreshold    | `1`           | Success threshold for readiness probe                                              |
| image.probes.readiness.failureThreshold    | `3`           | Failure threshold for readiness probe                                              |
| image.probes.startup.enabled               | `true`        | Enable/disable startup probe                                                       |
| image.probes.startup.custom                | `{}`          | Custom startup probe command. When defined, it will override the default command   |
| image.probes.startup.initialDelaySeconds   | `5`           | Initial delay seconds for startup probe                                            |
| image.probes.startup.timeoutSeconds        | `5`           | Timeout seconds for startup probe                                                  |
| image.probes.startup.periodSeconds         | `10`          | Period seconds for startup probe                                                   |
| image.probes.startup.successThreshold      | `1`           | Success threshold for startup probe                                                |
| image.probes.startup.failureThreshold      | `10`          | Failure threshold for startup probe                                                |

### Additional parameters

Additional parameters may be found in the [values.yaml](values.yaml) and dependencies.
See dependent charts for the description of available parameters.

## Existing credential Secret

| Parameter | Default | Description |
| --- | --- | --- |
| `database.existingSecret` | `""` | Namespace-local Secret containing `userlist.txt` |

A nonempty name takes precedence over inline credentials and suppresses the matching generated credential Secret. Empty keeps the current generated-Secret behavior. The referenced bundle must exist in the release namespace before the workload starts, and its name must differ from `pg-bouncer-secret`, the Secret that the chart generates. Secret contents are not read during rendering; update the workload explicitly after changing external credentials.

The key contains the complete userlist file. PgBouncer reads two quotation marks inside a quoted name or password as one, and takes a backslash as it is. Keep the nonsecret database username used by auth_user configured.
