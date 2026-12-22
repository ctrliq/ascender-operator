#### Pods termination grace period

When a task pod is stopped (a restart, a rollout, an eviction), its process
does not wait for its jobs to finish. It hands them over:

* a job whose playbook runs somewhere else, in a container group pod or on an
  execution node, is detached from. Another task pod picks up reading its
  output where this one stopped, and the job carries on;
* a job that had not started yet, and a project or inventory update, goes back
  to pending and starts again on another node;
* a job launched with passwords, which are not kept anywhere another node
  could read them, is stopped;
* a job running in the task container itself cannot outlive it and fails.

`termination_grace_period_seconds` is how long the task pod is given to do
that. The operator sets the pod's
[`terminationGracePeriodSeconds`](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#pod-termination)
to it, and tells the task process to finish within 15 seconds less
(`ASCENDER_SHUTDOWN_TIMEOUT`), so that the kubelet does not kill it in the
middle. Unset, the pod gets 45 seconds and the process 30. A value below 20 is
taken as 20, so that the process has 5 seconds and the kubelet 15 more.

There is no `PreStop` hook any more, and nothing waits for running jobs before
an upgrade: `upgrade_drain_timeout` is still accepted in the spec and has no
effect.

| Name                             | Description                                               | Default |
| -------------------------------- | --------------------------------------------------------- | ------- |
| termination_grace_period_seconds | Seconds the task pod is given to terminate (at least 20)  | 45      |
