#### Session Cookie Secure Setting

`session_cookie_secure` decides whether the web container marks its cookies
(session, CSRF) `Secure` and sends the `Strict-Transport-Security` header
(`ASCENDER_SESSION_COOKIE_SECURE`). A browser sends a `Secure` cookie over
HTTPS only, so turn it on for a deployment reached over HTTPS and leave it off
for one reached over plain HTTP, such as a NodePort service, or nobody can
sign in.

There is no separate setting for the CSRF cookie: `csrf_cookie_secure` is
still accepted in the spec and has no effect.

| Name                  | Description           | Default |
| --------------------- | --------------------- | ------- |
| session_cookie_secure | Session Cookie Secure | 'False' |

Example configuration of the `session_cookie_secure` setting:

```yaml
  spec:
    session_cookie_secure: 'True'
```
