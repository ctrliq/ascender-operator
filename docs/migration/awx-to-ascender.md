# Moving a deployment from the AWX kind to the Ascender kind

The operator serves two API groups for the same four resources: `awx.ansible.com` with
`AWX`, `AWXBackup`, `AWXRestore` and `AWXMeshIngress`, and `ascender.ansible.com` with
`Ascender`, `AscenderBackup`, `AscenderRestore` and `AscenderMeshIngress`.

Nothing has to move. An existing `AWX` keeps reconciling exactly as before, through the
same playbook and the same roles.

## What differs between the two

A CRD belongs to exactly one API group, and a conversion webhook converts between
versions within a group, never across groups. `AWX` and `Ascender` are therefore two
different objects with separate storage, and `kubectl get ascender` will not show an
existing AWX.

They also no longer name things the same way. `deployment_type` follows the kind, so a
deployment created as an `Ascender` calls its database `ascender`, gives its objects
`app.kubernetes.io/managed-by: ascender-operator`, and mounts an
`<name>-ascender-configmap`. A deployment created as an `AWX` says `awx` in all three.

That is what makes moving one across more than a relabelling. `deployment_type` appears
in `spec.selector.matchLabels` on the two Deployments and the postgres StatefulSet, and
Kubernetes does not allow a selector to change after creation, so those three have to be
recreated. The database has to be renamed too, and nothing may be connected to it while
that happens.

## So this is a migration with downtime

`hack/migrate-awx-to-ascender.sh` performs it.

```bash
./hack/migrate-awx-to-ascender.sh -n <namespace> <name>            # prints the plan, changes nothing
./hack/migrate-awx-to-ascender.sh -n <namespace> <name> --apply    # performs it
```

In order, it:

- refuses unless the `Ascender` CRD is installed, the named `AWX` exists, no `Ascender`
  of that name is in the way, every deployment and statefulset is ready, and the web and
  task Deployments are not scaled to zero
- for a managed database, refuses unless there is exactly one postgres StatefulSet and it
  runs the postgres major the operator expects (see below)
- records every object carrying an owner reference to the resource, and the uid of every
  pod, to a state directory
- sets `web_replicas` and `task_replicas` to zero on the resource, so that a reconcile
  cannot bring them back, then scales the web and task Deployments to zero and waits for
  their pods to go, which is where the deployment stops serving. The saved spec keeps the
  real counts, and the new resource is made from it
- renames the database and its role to `ascender` inside the postgres pod, and writes both
  into the postgres configuration secret (a managed database only)
- deletes the resource with `--cascade=orphan`, then deletes the two Deployments and, for
  a managed database, the postgres StatefulSet, whose selectors cannot be changed
- creates the `Ascender` from the saved spec, under the same name, and copies the status
  across so the secret names and `upgradedPostgresVersion` are not derived again
- repoints the owner references of everything that survived, and drops the leftover
  `<name>-awx-configmap` and `<name>-awx-pre-stop-scripts`
- waits for the operator to rebuild what it removed, which is where serving resumes

## What is never copied

The data. The PersistentVolumeClaim comes from `volumeClaimTemplates` and carries no
owner reference to the resource, so it is not deleted and the rebuilt StatefulSet binds
the same volume. The database is renamed in place rather than dumped and reloaded, and
the secrets outlive the resource because `garbage_collect_secrets` defaults to `false`.

## Upgrading postgres at the same time

An operator upgrade that raises the postgres major, such as 15 to 18, moves the data
itself the next time it reconciles the `AWX`. It streams a `pg_dump` from the running
`<name>-postgres-15-0` pod into a new `<name>-postgres-18` StatefulSet, then deletes the
old one. It starts only from that running pod: with no older pod, it assumes the upgrade
already happened.

This script deletes the postgres StatefulSet as one of the objects it recreates. Run before
the upgrade, it would take that pod away, and the operator would start an empty
`<name>-postgres-18` beside the real data. So the script refuses until the upgrade is
over: one postgres StatefulSet, named for the version the operator runs, with web and
task scaled back up. The oldest installs' unversioned `<name>-postgres` counts as an older
one too. Let the upgraded operator finish with the `AWX` first, then migrate.

The expected version is 18, the operator's `supported_pg_version`. Pass
`--expect-pg-version` only if you run an operator that expects another.

## An external database

The postgres configuration secret is the one the resource's
`spec.postgres_configuration_secret` names, or `<name>-postgres-configuration` when it
names none, as for the operator. When it says `type: unmanaged`, the database is left
alone. The operator reads the database name and user from that secret, whichever kind
the resource is, so nothing about the database has to change. The script moves the
resource and rebuilds the web and task Deployments, and skips everything to do with
postgres.

## Reversing it

The state directory is what makes the move reversible, database included. It holds a
copy of the postgres configuration secret, password included, so the script makes it
readable by its owner only:

```bash
./hack/migrate-awx-to-ascender.sh -n <namespace> <name> --rollback --state-dir <dir> --apply
```

## If it stops part way

Carry on from the saved state rather than starting again:

```bash
./hack/migrate-awx-to-ascender.sh -n <namespace> <name> --apply --resume --state-dir <dir>
```

Every step is written to tolerate being run twice: a rename that has already happened is
skipped, judged by the names the database has rather than the secret, and a resource that
already exists is left alone. Once the new resource exists, the workloads the operator has
rebuilt for it are not removed a second time. `source.json` is the last file the save step
writes, so a directory without it has nothing to resume. A run that reaches the end
writes `<state-dir>/done`, and every `--apply` clears it first, so a directory without it
belongs to a run that did not finish.

## Afterwards

Recreate any backup or restore objects for this deployment as `AscenderBackup` and
`AscenderRestore`. They default to `deployment_kind: AWX` and will no longer find it.
