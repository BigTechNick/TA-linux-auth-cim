#!/usr/bin/env python3
"""Writes made-up events to tests/samples, one per line, one file per sourcetype."""
import os

I = "2026-01-01T10:00:00.123456-06:00 host1 "
U = "Jan  1 10:00:00 host1 "
S = "pam_sss(sshd:auth): authentication {}; logname= uid=0 euid=0 tty=ssh ruser= rhost={} user={}"
AUDIT = ("type=USER_MGMT msg=audit(1767283200.{0}:{0}): pid=9 uid=0 auid=1001 ses=5 msg='op={1} grp=\"wheel\" "
         "acct=\"jdoe\" exe=\"/usr/sbin/usermod\" hostname=host1 addr=? terminal=pts/0 res=success'")
SAMPLES = {
    "linux_secure": [
        I + "sshd[11]:info: Accepted publickey for jdoe from 192.0.2.10 port 50001 ssh2: RSA SHA256:abc",
        I + "sshd[12]:info: Failed password for invalid user mallory from 2001:db8::5 port 50002 ssh2",
        I + "sshd[13]:info: Invalid user mallory from 192.0.2.11 port 50003",
        I + "sshd[14]:info: Connection closed by invalid user mallory 192.0.2.11 port 50004 [preauth]",
        U + "sshd[15]: " + S.format("success", "192.0.2.12", "asmith"),
        U + "sshd[16]: " + S.format("failure", "192.0.2.13", "asmith"),
        I + "su[17]:info: pam_unix(su:session): session opened for user appuser by (uid=0)",
        U + "sudo: pam_unix(sudo-i:session): session opened for user root by (uid=0)",
        U + "su: pam_unix(su-l:session): session opened for user root(uid=0) by (uid=1001)",
        U + "usermod[18]: change user 'jdoe' home from '/home/a' to '/home/b'",
        U + "usermod[19]: change user 'jdoe' password",
        U + "chage[20]: changed password expiry for jdoe",
        # Left to the Unix add-on, or not a login: nothing may be extracted.
        U + "sshd[21]: Accepted publickey for jdoe from 192.0.2.10 port 50001 ssh2",
        U + "sudo: pam_unix(sudo:session): session opened for user root by jdoe(uid=1001)",
        U + "usermod[22]: add 'jdoe' to group 'wheel'",
        I + "sshd[23]:info: Accepted key RSA SHA256:abc found at /home/jdoe/.ssh/authorized_keys:1",
    ],
    "linux_audit": [AUDIT.format(101, "add-user-to-group"), AUDIT.format(102, "add-user-to-shadow-group")],
    "syslog": [
        U + "sshd[31]: Connection from 192.0.2.10 port 50001 on 192.0.2.20 port 22",
        U + "sshd[32]: Disconnected from invalid user mallory 192.0.2.11 port 50004 [preauth]",
        U + "systemd[1]: Unit example.service entered failed state.",
    ],
}

if __name__ == "__main__":
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples")
    for sourcetype, events in SAMPLES.items():
        with open(os.path.join(here, sourcetype + ".log"), "w") as f:
            f.writelines(e + "\n" for e in events)
