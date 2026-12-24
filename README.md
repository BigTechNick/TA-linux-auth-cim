# CIM Add-on for Linux Authentication

Splunk add-on `TA-linux-auth-cim`, version 1.0.0. See `TA-linux-auth-cim/README.md`.

## Build and test

```
python3 tests/run_tests.py
python3 tools/package.py TA-linux-auth-cim dist
splunk-appinspect inspect dist/TA-linux-auth-cim-<version>.tgz --mode precert --included-tags cloud
```

Tests use made-up events (no Splunk needed). Apache-2.0. Not affiliated with Splunk.
