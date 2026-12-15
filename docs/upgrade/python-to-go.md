### Moving to the web and task containers

From Ascender 26 the application is two containers, `ascender-web` and
`ascender-task`, in place of the single Python image and the services that ran
around it. This operator deploys those. It reconciles the same `Ascender` (and
`AWX`) resources, under the same names, against the same database, so an
existing deployment is upgraded in place by upgrading the operator.

This page is what changes when it does, and what to check first.

#### What a deployment is made of now

| Before | Now |
| --- | --- |
| Web pod: nginx, uvicorn, Valkey, rsyslog | Web pod: `ascender-web`, serving the API and the user interface on one port |
| Task pod: the dispatcher and its services, Valkey, rsyslog, the receptor sidecar | Task pod: `ascender-task` and the receptor sidecar |
| Migrations and bootstrap run with `ascender-manage` inside the web pod | The migration Job, which runs the web image's own commands |

The Deployments, the Service, the ServiceAccount, the Secrets, the ConfigMap
and the volume claims keep their names and their labels, and the Service still
reaches the web container on port 8052, so an Ingress, a Route or a NodePort in
front of it is untouched.

The Python image is not used anywhere any more. The database schema is still
the one the Python application's migrations created, at their last
(`0233_job_monitor_lease`), and the web image carries it: the migration Job
runs `ascender-web migrate`, which creates the schema in the empty database
of a new deployment and checks that an existing one is at that level, and
then the commands that create the administrator, the default execution
environments and the preload data. The Job runs again only when something it
depends on changes (an image, the execution environments, the administrator)
and after a restore.

#### Before upgrading the operator

1. Bring the deployment to the last release of the Python application, with
   the operator that deploys it, and let its migrations finish. That is the
   one thing only the Python application can do: the web and task containers
   need the database at the level that release leaves it at, and refuse one
   that is not. Nothing is harmed by trying early. The migration Job runs
   first, while the Python containers are still serving, fails with the
   migrations the database lacks named in its log, and the deployment stays
   as it was until it has been brought there.

2. Take a backup with an `AscenderBackup` (or `AWXBackup`).

3. Remove any operator still installed under the old `awx-operator-` prefix,
   with `hack/rename-operator-objects.sh`, or scale it to zero. This operator
   elects its leader as `ascender-operator`; one from before elected as
   `awx-operator`. Two operators holding different leases are both active, and
   the old one would reconcile every deployment back to the Python containers
   while this one reconciles it forward.

    ```
    kubectl -n <namespace> scale deployment awx-operator-controller-manager --replicas=0
    ```

    An operator already named `ascender-operator-controller-manager` needs
    nothing: its Deployment is replaced, and the old pod is stopped before the
    new one starts.

4. Look at the spec of each deployment for what this operator refuses. It does
   so before changing anything, so a deployment it refuses keeps running on
   the Python containers, with the reason in its `Failure` condition and in
   the operator's log, until its spec is changed.

    | In the spec | Why it is refused | What to do |
    | --- | --- | --- |
    | `image` naming the Python image, or `image_version` below 26.0.0 | The pin is to the image being replaced | Remove both, or point them at `ascender-web`; see [Deploying a specific version](../user-guide/advanced-configuration/deploying-a-specific-version-of-awx.md) |
    | `ingress_path` other than `/` | The web container serves from the root of its host name | Give the deployment a host name of its own |
    | `api_urlpattern_prefix` | The API is served at `/api/` only | Remove it |

5. Look for what stops applying. These are accepted, so that the resource
   still validates, and ignored; the operator's log names the ones a spec sets.

    | In the spec | What replaces it |
    | --- | --- |
    | `extra_settings_files` | The web and task containers read no Python files. Move what the files set into `extra_settings` |
    | `csrf_cookie_secure` | `session_cookie_secure` covers both cookies |
    | `upgrade_drain_timeout` | A stopping task container hands its jobs over; see [Pods termination grace period](../user-guide/advanced-configuration/pods-termination-grace-period.md) |
    | `task_liveness_*` | The task container has no liveness probe; `task_readiness_*` still apply |
    | `redis_*`, `rsyslog_*`, `nginx_*`, `uwsgi_listen_queue_size`, `ipv6_disabled`, `broadcast_websocket_secret`, `development_mode` | Those containers and services are gone |
    | `metrics_utility_*` | metrics-utility is part of the Python image and is not deployed. CronJobs an earlier operator created are left in place and should be removed |

    `web_args`, `task_args`, `web_command` and `task_command` still apply, to
    the new containers. A spec that set them for the Python image's launch
    scripts must drop them.

6. Read `extra_settings` again. They still apply, as settings the deployment
   decides, but only for settings the application registers, with values the
   API would take: a setting of Django's own, or a value that was Python
   code (`LDAPSearch(...)`), is skipped, with a line in the containers' logs.
   See [Extra Settings](../user-guide/advanced-configuration/extra-settings.md).

#### What the upgrade does

When this operator first reconciles a deployment that still runs the Python
containers, it:

1. runs the migration Job and waits for it, with the Python containers still
   serving. If it does not complete (a database not yet at the level, most
   likely), the reconcile stops there, nothing else has changed, and it tries
   again; the Job's log says why;
2. scales the web and task Deployments to zero and waits for their pods to go.
   The two generations are never run side by side: each would dispatch jobs
   its own way against one database. Jobs running at that moment are lost, as
   in any restart of the Python task pods, so pick a quiet time;
3. applies the new Deployments, which start the web and task containers.

The task pods register as new control nodes, under their pod names as before,
in the `controlplane` instance group, and the instances of pods that are gone
are removed once the others notice, as before. Nothing in the task pod needs
privileges: jobs run in the pods of container groups, and project updates in
the receptor sidecar, in the control plane execution environment.

A session cookie from before the upgrade is not recognised by the web
container, so everyone signs in again once.

#### Known gaps

These worked with the Python containers and do not with the web and task
containers. They are limits of the containers, not of a particular deployment.

* **A path below the host name** (`ingress_path`) and **an API path prefix**
  (`api_urlpattern_prefix`), which are refused, as above.
* **A liveness probe for the task container.**
