# Migrating data from an old AWX instance

To migrate data from an older AWX installation, you must provide some information via Secrets.

## Before You Start: Upgrade the Old Installation

This operator deploys the `ascender-web` and `ascender-task` containers, and they do not run the Python application's database migrations. Their `migrate` command creates the schema in an empty database and checks the level of an existing one. It does not bring an older database forward.

A database that is imported or reused must therefore already be at the level the last release of the Python application leaves it at (`0233_job_monitor_lease`). Upgrade the old installation to that release, with the tooling that deployed it, and let its migrations finish before you follow this page. [Moving to the web and task containers](../upgrade/python-to-go.md) describes that step.

If the database is not at that level, the migration Job fails, with the migrations the database lacks named in its log, and the web and task containers are not started:

```
kubectl -n <target-namespace> logs job/<resourcename>-migration-<key> --all-containers
```

Data is imported from an old database once. If it was imported before the old installation was upgraded, the copy cannot be brought forward: upgrade the old installation, delete the new Ascender object and its PostgreSQL volume claim, and apply it again.

## Creating Secrets for Migration

### Secret Key

You can find your old secret key in the inventory file you used to deploy AWX in releases prior to version 18.

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: <resourcename>-secret-key
  namespace: <target-namespace>
stringData:
  secret_key: <old-secret-key>
type: Opaque
```

**Note**: `<resourcename>` must match the `name` of the Ascender object you are creating. In our example below, it is `ascender`.

### Old Database Credentials

The secret should be formatted as follows:

```yaml
---
apiVersion: v1
kind: Secret
metadata:
  name: <resourcename>-old-postgres-configuration
  namespace: <target namespace>
stringData:
  host: <external ip or url resolvable by the cluster>
  port: "<external port, this usually defaults to 5432>"    # quotes are required
  database: <desired database name>
  username: <username to connect as>
  password: <password to connect with>
type: Opaque
```

> For `host`, a URL resolvable by the cluster could look something like `postgresql.<namespace>.svc.<cluster domain>`, where `<namespace>` is filled in with the namespace of the AWX deployment you are migrating data from, and `<cluster domain>` is filled in with the internal kubernretes cluster domain (In most cases it's `cluster.local`).

If your AWX deployment is already using an external database server or its database is otherwise not managed
by the AWX deployment, you can instead create the same secret as above but omit the `-old-` from the `name`.
In the next section pass it in through `postgres_configuration_secret` instead, omitting the `_old_`
from the key and ensuring the value matches the name of the secret. This will make Ascender pick up on the existing
database, which must already be at the level described above: pending migrations of the Python application are not
applied to it. It is strongly recommended to backup your database beforehand.

The postgresql pod for the old deployment is used when streaming data to the new postgresql pod.  If your postgresql pod has a custom label,
you can pass that via the `postgres_label_selector` variable to make sure the postgresql pod can be found.

## Deploy Ascender

When you apply your Ascender object, you must specify the name to the database secret you created above:

```yaml
apiVersion: ascender.ansible.com/v1beta1
kind: Ascender
metadata:
  name: ascender
spec:
  old_postgres_configuration_secret: <resourcename>-old-postgres-configuration
  secret_key_secret: <resourcename>-secret-key
  ...
```
## Important Note
If you intend to put all the above in one file, make sure to separate each block with three dashes like so:

```yaml
---
# Secret key

---
# Database creds

---
# AWX Config
```
Failing to do so will lead to an inoperable setup.
