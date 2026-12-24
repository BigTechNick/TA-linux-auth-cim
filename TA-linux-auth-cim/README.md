# CIM Add-on for Linux Authentication

Version 1.0.0. App ID (folder name): `TA-linux-auth-cim`.

Fills gaps that the Splunk Add-on for Unix and Linux leaves in Linux logins and account changes, for
the CIM Authentication and Change data models. It adds to that add-on and does not replace it.

> Independent project, not affiliated with or endorsed by Splunk. See NOTICE.

## What it adds

| Sourcetype | Message | Result |
|---|---|---|
| `linux_secure` | SSH results with a severity after the process ID: `sshd[12]:info: Accepted ...` | `user`, `src`, `src_port`, `action` |
| `linux_secure` | Lines that start with an ISO date | `dest` |
| `linux_secure` | SSH passwords checked by SSSD: `pam_sss(sshd:auth): authentication success` or `failure` | `user`, `src`, `action` |
| `linux_secure` | `su` and `sudo` sessions with no name after "by": `session opened for user root by (uid=0)` | `user`, `src_user`, `action` |
| `linux_secure` | `usermod` user changes and `chage` password expiry | Change model |
| `linux_audit` | User added to or removed from a group | Change model, with `user`, `object`, `action` |
| `syslog` | SSH `Connection from` and invalid user messages | `src`, `action` |

## Requirements

* Splunk Add-on for Unix and Linux (Splunkbase 833). Written against 10.3.4.
* Splunk Common Information Model Add-on (Splunkbase 1621)

## Where to install

| Splunk instance | Install? |
|---|---|
| Search heads (including Splunk Cloud and Enterprise Security) | Yes |
| Forwarders, indexers | No (search-time settings only) |

## Before you install

* **su and sudo sessions become successful logins.** The Unix add-on already tags them as
  authentication, but gives those with no name after "by" no `action`. With this add-on they get
  `action=success`. On busy servers that can be many events. Check any search that counts successful logins.
* **SSSD logins are off by default.** Most servers also write `Accepted ... for` for the same login,
  so tagging both would count it twice. If yours write only the `pam_sss` line, turn on the event type
  `linux_cim_sssd_login` under Settings > Event types. This search shows how many servers write each:

```
index=<your index> sourcetype=linux_secure sshd* (pam_sss OR Accepted) earliest=-1h
| eval line=case(match(_raw,"pam_sss\(sshd:auth\): authentication success"),"pam_sss",match(_raw,"Accepted \S+ for "),"accepted")
| stats count(eval(line="pam_sss")) as pam_sss count(eval(line="accepted")) as accepted by host
```

## Event types

| Event type | Tags | Default |
|---|---|---|
| `linux_cim_account_modified` | account, change, management | On |
| `linux_cim_group_member` | account, change, management | On |
| `linux_cim_sssd_login` | authentication | Off |

## Check after installing

```
index=<your index> sourcetype=linux_secure tag=authentication earliest=-1h
| stats count count(user) as user count(dest) as dest by app action
```

## Release notes

### 1.0.0

* First release.

## Support

Community-supported, best effort, through Splunkbase. Licensed under Apache 2.0.
