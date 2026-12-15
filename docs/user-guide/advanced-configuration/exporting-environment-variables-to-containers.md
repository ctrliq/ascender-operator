#### Exporting Environment Variables to Containers

If you need to export custom environment variables to your containers.

| Name              | Description                                            | Default |
| ----------------- | ------------------------------------------------------ | ------- |
| task_extra_env    | Environment variables to be added to Task container    | ''      |
| web_extra_env     | Environment variables to be added to Web container     | ''      |
| ee_extra_env      | Environment variables to be added to EE container      | ''      |

> :warning: The `ee_extra_env` will only take effect to the globally available Execution Environments. For custom `ee`, please [customize the Pod spec](https://docs.ansible.com/ansible-tower/latest/html/administration/external_execution_envs.html#customize-the-pod-spec).

The web and task containers are configured through their environment, so these
are also how a setting the operator has no field for is passed, for example
`ASCENDER_ALLOWED_HOSTS` or `ASCENDER_CSRF_TRUSTED_ORIGINS` on the web container.

Example configuration of environment variables

```yaml
  spec:
    task_extra_env: |
      - name: MYCUSTOMVAR
        value: foo
    web_extra_env: |
      - name: MYCUSTOMVAR
        value: foo
    ee_extra_env: |
      - name: MYCUSTOMVAR
        value: foo
```
