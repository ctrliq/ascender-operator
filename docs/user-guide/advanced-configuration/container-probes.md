#### Container Probes
These parameters control the liveness and readiness probes of the web and task
containers.

> [!ALERT]
> The probes are disabled by default. To enable them, set the *_period parameters. For example:

```

web_liveness_period: 15
web_readiness_period: 15
task_readiness_period: 15
```

The task container has no liveness probe: `task_liveness_*` are still accepted
in the spec, so that a resource written for an earlier operator applies, and
have no effect. A task process that cannot go on exits, which restarts the
container, and the other nodes mark one that stops checking in as unavailable.

#### Web Container Liveness Check

The liveness probe opens a TCP connection to the web container's port. It fails
when the process is no longer accepting connections; it does not depend on the
database, so a database outage does not restart the web pods.

| Name         | Description                        | Default |
| -------------| -----------------------------------|---------|
| web_liveness_period | Time period in seconds between each probe check.  The value of 0 disables the probe. | 0    |
| web_liveness_initial_delay | Initial delay before starting probes in seconds | 5   |
| web_liveness_failure_threshold| Number of consecutive failure events to identify failure of container | 3    |
| web_liveness_timeout | Number of seconds to wait for a probe response from container | 1    |

#### Web Container Readiness Check

This is an HTTP check against `/api/v2/ping/`, which reads the database, to
confirm the container is able to answer requests.

| Name         | Description                        | Default |
| -------------| ---------------------------------- | ------- |
| web_readiness_period | Time period in seconds between each probe check.  The value of 0 disables the probe. | 0    |
| web_readiness_initial_delay | Initial delay before starting probes in seconds | 20   |
| web_readiness_failure_threshold| Number of consecutive failure events to identify failure of container | 3    |
| web_readiness_timeout | Number of seconds to wait for a probe response from container | 1    |

#### Task Container Readiness Check

This is a command probe, `ascender-task check_instance_ready`: it succeeds once the pod's instance is registered and its health check has made it ready.

| Name         | Description                        | Default |
| -------------| ---------------------------------- | ------- |
| task_readiness_period | Time period in seconds between each probe check.  The value of 0 disables the probe. | 0    |
| task_readiness_initial_delay | Initial delay before starting probes in seconds | 20   |
| task_readiness_failure_threshold| Number of consecutive failure events to identify failure of container | 3    |
| task_readiness_timeout | Number of seconds to wait for a probe response from container | 1    |
