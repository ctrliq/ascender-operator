#### Enabling LDAP Integration at Ascender bootstrap

LDAP can be configured from the spec with [extra settings](./extra-settings.md), each value as `/api/v2/settings/ldap/` would take it. The bind password comes from `ldap_password_secret`, and the server's certificate authority from `ldap_cacert_secret`; see [Trusting a Custom Certificate Authority](./trusting-a-custom-certificate-authority.md).

```yaml
  ldap_password_secret: <resourcename>-ldap-password
  extra_settings:
    - setting: AUTH_LDAP_SERVER_URI
      value: "ldaps://ad01.abc.com:636 ldaps://ad02.abc.com:636"

    - setting: AUTH_LDAP_BIND_DN
      value: "CN=LDAP User,OU=Service Accounts,DC=abc,DC=com"

    - setting: AUTH_LDAP_USER_SEARCH
      value:
        - "DC=abc,DC=com"
        - SCOPE_SUBTREE
        - "(sAMAccountName=%(user)s)"

    - setting: AUTH_LDAP_GROUP_SEARCH
      value:
        - "OU=Groups,DC=abc,DC=com"
        - SCOPE_SUBTREE
        - "(objectClass=group)"

    - setting: AUTH_LDAP_GROUP_TYPE
      value: GroupOfNamesType

    - setting: AUTH_LDAP_USER_ATTR_MAP
      value:
        first_name: givenName
        last_name: sn
        email: mail

    - setting: AUTH_LDAP_REQUIRE_GROUP
      value: "CN=operators,OU=Groups,DC=abc,DC=com"

    - setting: AUTH_LDAP_USER_FLAGS_BY_GROUP
      value:
        is_superuser:
          - "CN=admin,OU=Groups,DC=abc,DC=com"

    - setting: AUTH_LDAP_ORGANIZATION_MAP
      value:
        abc:
          admins: "CN=admin,OU=Groups,DC=abc,DC=com"
          remove_users: false
          remove_admins: false
          users: true

    - setting: AUTH_LDAP_TEAM_MAP
      value:
        admin:
          remove: true
          users: "CN=admin,OU=Groups,DC=abc,DC=com"
          organization: abc
```

> **NOTE:** A spec written for the Python application gave some of these as Python (`LDAPSearch(...)`, `GroupOfNamesType()`). Those are not read any more; write them as above.
