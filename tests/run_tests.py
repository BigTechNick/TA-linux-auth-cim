#!/usr/bin/env python3
"""Runs the add-on's extractions over tests/samples with Perl. python3 tests/run_tests.py"""
import configparser
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "TA-linux-auth-cim", "default")
PERL = r'my ($r,$s)=@ARGV; if (my @g = $s =~ /$r/) { print join("\x1f", "ok", map { defined $_ ? $_ : "" } @g); }'


def conf(name):
    c = configparser.RawConfigParser(delimiters=("=",), strict=True)
    c.optionxform = str
    c.read(os.path.join(D, name))
    return c


PROPS, TRANS, TYPES = conf("props.conf"), conf("transforms.conf"), conf("eventtypes.conf")


def extract(sourcetype, raw):
    fields = {}
    for key in sorted(k for k in PROPS[sourcetype] if k.startswith("REPORT-")):
        for name in PROPS[sourcetype][key].split(","):
            t = TRANS[name.strip()]
            out = subprocess.run(["perl", "-e", PERL, t["REGEX"], raw], capture_output=True, text=True, check=True).stdout
            if not out:
                continue
            groups = out.split("\x1f")
            for k, v in re.findall(r'(\w+)::("[^"]*"|\S+)', t["FORMAT"]):
                v = groups[int(v[1:])] if v.startswith("$") else v.strip('"')
                if v:
                    fields.setdefault(k, v)
    return fields


ISO = {"dest": "host1"}
SESSION = dict(authentication_service="pam_unix", signature="session opened for user")
CHANGE = dict(action="modified", change_type="AAA", object_category="user", status="success", object="jdoe")
WANT = {
    "linux_secure": [
        dict(ISO, app="ssh", vendor_action="Accepted", user="jdoe", src="192.0.2.10", src_port="50001"),
        dict(ISO, app="ssh", vendor_action="Failed", user="mallory", src="2001:db8::5", src_port="50002", reason="Failed password"),
        dict(ISO, app="ssh", user="mallory", src="192.0.2.11", src_port="50003", reason="Invalid user"),
        dict(ISO, app="ssh", user="mallory", src="192.0.2.11", src_port="50004", reason="invalid user"),
        dict(app="ssh", action="success", user="asmith", src="192.0.2.12"),
        dict(app="ssh", action="failure", user="asmith", src="192.0.2.13"),
        dict(ISO, **SESSION, app="su", user="appuser", src_user_id="0"),
        dict(SESSION, app="sudo", user="root", src_user_id="0"),
        dict(SESSION, app="su", user="root", src_user_id="1001"),
        dict(CHANGE, command="usermod", object_attrs="home"),
        dict(CHANGE, command="usermod", object_attrs="password"),
        dict(CHANGE, command="chage", object_attrs="password expiry"),
        {}, {}, {}, ISO,
    ],
    "linux_audit": [{"id": "jdoe"}, {}],
    "syslog": [dict(src="192.0.2.10", src_port="50001"), dict(action="failure"), {}],
}


def main():
    bad = total = 0
    for sourcetype, wants in WANT.items():
        with open(os.path.join(HERE, "samples", sourcetype + ".log")) as f:
            lines = f.read().splitlines()
        assert len(lines) == len(wants), sourcetype
        for raw, want in zip(lines, wants):
            total += 1
            got = extract(sourcetype, raw)
            if got != want:
                bad += 1
                print("FAIL", raw, "\n  got ", got, "\n  want", want)
    used = {n.strip() for s in PROPS.sections() for k, v in PROPS[s].items() if k.startswith("REPORT-") for n in v.split(",")}
    checks = {
        "each capture fills one field": all(TRANS[s].get("FORMAT", "").count(f"${n}") <= 1
                                            for s in TRANS.sections() for n in range(1, 10)),
        # Splunk ignores a search-time REGEX that has no capture group.
        "every pattern has a capture group": all(re.compile(TRANS[s]["REGEX"]).groups
                                                 for s in TRANS.sections() if "REGEX" in TRANS[s]),
        "every transform is used": used == {s for s in TRANS.sections() if "REGEX" in TRANS[s]},
        "no EVAL or FIELDALIAS": not [k for s in PROPS.sections() for k in PROPS[s] if k.startswith(("EVAL", "FIELDALIAS"))],
        "SSSD event type is off by default": TYPES["linux_cim_sssd_login"].get("disabled") == "1",
    }
    for name, ok in checks.items():
        total += 1
        if not ok:
            bad += 1
            print("FAIL", name)
    print(f"{total - bad} of {total} passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
