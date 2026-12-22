#### Disable All Schedules

With `disable_all_schedules`, you can set `DISABLE_ALL_SCHEDULES` for the web and task containers.

Set this to `True` when restoring into disaster recovery so schedules stay disabled after the application starts.  You are still able to manually run and test jobs, but any scheduled jobs will not execute, and will show as disabled in the UI.


| Name                  | Description               | Default |
| --------------------- | ------------------------- | ------- |
| disable_all_schedules | Disable All Schedules     | False   |

Example configuration of the `disable_all_schedules` setting:

```yaml
  spec:
    disable_all_schedules: 'True'
```