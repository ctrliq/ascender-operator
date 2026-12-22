#### Service Account

It is possible to modify some `SecurityContext` proprieties of the various deployments and stateful sets if needed.

| Name                               | Description                                  | Default |
| ---------------------------------- | -------------------------------------------- | ------- |
| security_context_settings          | Pod-level SecurityContext for Task and Web deployments | {}      |
| postgres_security_context_settings | Container-level SecurityContext for the managed PostgreSQL | {}      |
| restricted_security_context        | Make operator-managed pods Pod Security Admission `restricted` compliant | false   |


Example configuration securityContext for the Task and Web deployments:

```yaml
spec:
  security_context_settings:
    runAsNonRoot: true
    seccompProfile:
      type: RuntimeDefault
```

`security_context_settings` is set on the pods, so it takes the fields of a pod's `securityContext`. Fields that belong to a container, such as `allowPrivilegeEscalation` and `capabilities`, are not valid there and Kubernetes drops them without an error. To set those on every container, use `restricted_security_context`, described below.


```yaml
spec:
  postgres_security_context_settings:
    runAsNonRoot: true
```


#### Restricted Pod Security Admission

Setting `restricted_security_context: true` renders the operator-managed pods (web, task, the migration job, and the managed postgres) to comply with the [Pod Security Admission `restricted`](https://kubernetes.io/docs/concepts/security/pod-security-standards/#restricted) standard: every container sets `allowPrivilegeEscalation: false` and drops all capabilities, and the pods run as non-root with the `RuntimeDefault` seccomp profile. It defaults to `false`, which leaves the generated resources unchanged.

```yaml
spec:
  restricted_security_context: true
```

`task_privileged` is still honored, and `security_context_settings` is merged last so it overrides these defaults. The managed postgres is made compliant for its default image; for a different image set `runAsUser` via `postgres_security_context_settings`, or use an external database.

On OpenShift, `runAsUser` and `fsGroup` are omitted so the cluster's SCC assigns them from the namespace's allocated range; `runAsNonRoot` and the `RuntimeDefault` seccomp profile are still applied. This avoids the pod being rejected for requesting a fixed UID/GID outside that range.

This option only covers operator-managed pods. Automation job pods are created at runtime from the container group's pod spec, which the operator does not manage, so to run jobs in a `restricted` namespace you must also set a compliant `pod_spec_override` on the container group.
