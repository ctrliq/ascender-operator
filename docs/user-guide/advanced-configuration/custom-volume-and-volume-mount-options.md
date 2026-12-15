# Custom Volume and Volume Mount Options

In a scenario where custom volumes and volume mounts are required to either overwrite defaults or mount configuration files.

| Name                               | Description                                              | Default |
| ---------------------------------- | -------------------------------------------------------- | ------- |
| extra_volumes                      | Specify extra volumes to add to the application pod      | ''      |
| web_extra_volume_mounts            | Specify volume mounts to be added to Web container       | ''      |
| task_extra_volume_mounts           | Specify volume mounts to be added to Task container      | ''      |
| ee_extra_volume_mounts             | Specify volume mounts to be added to Execution container | ''      |
| init_container_extra_volume_mounts | Specify volume mounts to be added to Init container      | ''      |
| init_container_extra_commands      | Specify additional commands for Init container           | ''      |

!!! warning
    The `ee_extra_volume_mounts` and `extra_volumes` will only take effect to the globally available Execution Environments. For custom `ee`, please [customize the Pod spec](https://docs.ansible.com/ansible-tower/latest/html/administration/external_execution_envs.html#customize-the-pod-spec).

Example configuration for ConfigMap

```yaml
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: <resourcename>-extra-config
  namespace: <target namespace>
data:
  ansible.cfg: |
    [defaults]
    remote_tmp = /tmp
    [ssh_connection]
    ssh_args = -C -o ControlMaster=auto -o ControlPersist=60s
```

Example spec file for volumes and volume mounts

```yaml
---
spec:
  ...
  extra_volumes: |
    - name: ansible-cfg
      configMap:
        defaultMode: 420
        items:
          - key: ansible.cfg
            path: ansible.cfg
        name: <resourcename>-extra-config
    - name: shared-volume
      persistentVolumeClaim:
        claimName: my-external-volume-claim

  init_container_extra_volume_mounts: |
    - name: shared-volume
      mountPath: /shared

  init_container_extra_commands: |
    # set proper permissions (rwx) for the awx user
    chmod 775 /shared
    chgrp 1000 /shared

  ee_extra_volume_mounts: |
    - name: ansible-cfg
      mountPath: /etc/ansible/ansible.cfg
      subPath: ansible.cfg
```

!!! warning
    **Volume and VolumeMount names cannot contain underscores(_)**

## Web Service

The web container serves the API and the user interface itself: there is no
nginx in front of it and no uwsgi behind it, so there is no nginx.conf to
extend and no listen queue or worker count to size. `uwsgi_listen_queue_size`
and the `nginx_*` fields are still accepted in the spec, so that a resource
written for an earlier operator applies, and have no effect.

## Custom Logos and Favicon

The user interface's files are built into the web image, so a logo or favicon
mounted over a path in the container is not served. The login logo is the
`CUSTOM_LOGO` setting, changed in the user interface under Settings, User
Interface, or through `/api/v2/settings/ui/`.

## Custom Ascender Configuration

Refer to the [Extra Settings](./extra-settings.md) documentation for customizing the Ascender configuration. What the web and task containers take from their
environment can be set with `web_extra_env` and `task_extra_env`; see
[Exporting Environment Variables to Containers](./exporting-environment-variables-to-containers.md).
