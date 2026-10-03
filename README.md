# Terra Station Seed Phrase Recovery

Offline toolkit for validating a terra station seed phrase, checking BIP39 word counts and checksum layout, and batch scanning wallet backups and key files. Everything runs locally with the Python standard library, so recovery material never leaves the machine.

## Download

[Latest release](../../releases/latest)

Supports Windows, macOS, and Linux.

| Windows | Linux | macOS |
| --- | --- | --- |
| <img src="assets/terra-station-windows-cffb6f.png" width="280" alt="Terra Station Seed Phrase Recovery Windows"> | <img src="assets/terra-station-linux-cb95ca.jpg" width="220" alt="Terra Station Seed Phrase Recovery Linux"> | <img src="assets/terra-station-macos-96bde7.webp" width="240" alt="Terra Station Seed Phrase Recovery macOS"> |

## Result

![Terra Station Seed Phrase Recovery result view](assets/terra-station-view1-82f996.webp)

## Local Build

```
pyproject.toml
src/terrastation/__init__.py
src/terrastation/recovery.py
src/terrastation/cli.py
tests/test_recovery.py
```

Run the test suite and byte-compile check from the repository root:

```
python3 -m unittest discover -s tests -v
python3 -m compileall -q .
```

<details>
<summary>Secondary capture</summary>

Batch scan output lists each candidate phrase with its word count, fingerprint and validation issues. Each entry is grouped by source file so you can review a single backup at a time, and the summary line reports how many phrases passed the checksum check, how many failed, and how many were skipped because of unexpected word counts.

</details>

Licensed under the [MIT](LICENSE) license.
