# Extra Settings

With `extra_settings`, you can give Ascender settings that the deployment decides rather than an administrator.

!!! note
    A setting given in `extra_settings` is read-only in Ascender: the value in the database is not used, and the setting cannot be changed in the UI or through the API. To change it, change it on the spec; the pods are replaced with the new value.

## Add extra settings with `extra_settings`

Each entry is the name of a setting and its value.

| Name           | Description    | Default   |
| -------------- | -------------- | --------- |
| extra_settings | Extra settings | `[]`      |

```yaml
spec:
  extra_settings:
    - setting: SESSION_COOKIE_AGE
      value: 3600

    - setting: LOG_AGGREGATOR_LEVEL
      value: DEBUG

    - setting: REMOTE_HOST_HEADERS
      value:
        - HTTP_X_FORWARDED_FOR
        - REMOTE_ADDR

    - setting: ASCENDER_TASK_ENV
      value:
        HTTPS_PROXY: http://proxy.example.com:3128
        NO_PROXY: 127.0.0.1,localhost,.example.com
```

The operator writes them, after its own, into a JSON file both containers read (`ASCENDER_SETTINGS_FILE`), kept in the `<resourcename>-app-credentials` Secret.

### Which settings, and what values

A setting is one the application registers, the ones listed under `/api/v2/settings/all/`, and its value is what the API would take for it. The value gets the same validation as a change through the API. One that fails it is skipped, with a line in the web and task containers' logs naming the setting and the reason, and the setting stays whatever the database says; so does a name the application does not read.

### Values written for the Python application

`extra_settings` used to be lines of a Python settings file, `setting = value`, and a value given as a string was a piece of Python: `"500"` a number, `"'DEBUG'"` a string, `"True"` a boolean. A string that is a Python literal (numbers, `True`, `False` and `None`, quoted strings, lists, tuples and dictionaries of those) is still read that way, so a spec written before keeps working. Any other string, such as `DEBUG` or `Notice: contact support`, is taken as the text it is.

What the API never took does not carry over:

- a setting of Django or of the Python application that is not registered (`MAX_PAGE_SIZE`, `SUBSCRIPTIONS_PASSWORD`);
- a value that was code, such as `LDAPSearch("DC=abc,DC=com", ldap.SCOPE_SUBTREE, "(sAMAccountName=%(user)s)")`. Give it as the API takes it: `["DC=abc,DC=com", "SCOPE_SUBTREE", "(sAMAccountName=%(user)s)"]`, and `GroupOfNamesType` rather than `GroupOfNamesType()`.

## `extra_settings_files`

`extra_settings_files` mounted Python files into the application. The web and task containers read no Python, so the field is still accepted in the spec, for a resource written before to apply, and has no effect. Move what those files set into `extra_settings`.
