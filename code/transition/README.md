# Cryptographic transition labs

Research cutoff: 14 December 2026. These exercises accompany the four-page program supplement, *Cryptographic Transition: AI, Quantum Risk, and Migration Evidence*.

| Lab | Notebook | Time | Deliverable |
| --- | --- | --- | --- |
| Evidence and resources | [01_evidence_and_resources.ipynb](../../notebooks/transition/01_evidence_and_resources.ipynb) | 60–90 min | Sourced claim ledger and sensitivity interpretation |
| PQ functions and TLS | [02_pqc_functions_and_tls.ipynb](../../notebooks/transition/02_pqc_functions_and_tls.ipynb) | 90–120 min | Versioned operation report and public handshake evidence |
| Custody migration | [03_custody_migration.ipynb](../../notebooks/transition/03_custody_migration.ipynb) | 120 min | Revised synthetic inventory and decision memo |

Use Python 3.10+ and OpenSSL 3.5+ with ML-KEM-768, ML-DSA-65, SLH-DSA-SHA2-128s, and X25519MLKEM768 support. **Reproduction baseline: Python 3.12.12 and OpenSSL 3.6.3.** Python scripts use only the standard library; notebooks need a Jupyter environment. The library version is reported at runtime. Select a different OpenSSL executable with `--openssl /path/to/openssl`; do not replace a system binary to run the lab. Algorithms are provided by OpenSSL, not implemented in teaching Python.

From the companion repository root:

```bash
python code/transition/evidence_models.py
python code/transition/pqc_functions.py
python code/transition/tls_evidence.py
python code/transition/custody_tabletop.py
python -m unittest discover -s code/transition -p 'test_*.py'
```

The TLS exercise binds a temporary loopback-only server. A restrictive sandbox may block local sockets; obtain the needed local execution permission or run in a permitted local environment. A blocked or unsupported exercise is not a pass. No external service is contacted. The temporary certificate is explicitly trusted and its hostname verified; its signature is classical EC. The local hybrid result establishes key-establishment behavior only.

Expected checks: valid ML-KEM agreement, fallback secret for same-length damaged ciphertext, valid signatures for both families, rejection of altered messages and wrong keys, verified hybrid handshake, and rejection of the classical-only peer. Private keys and shared secrets are never printed and temporary files are removed. A SPKI DER key size includes framing. Signature timing includes process startup, and parameter sets differ in security category; do not interpret this as an algorithm ranking.

The resource helper is deliberately incomplete hypothetical arithmetic, **not Google's attack model or a Q-day forecast**. The custody CSV contains fictional implementations and pedagogical policy fields. Its helper validates the schema and supplies questions; humans decide migration order.

Read the [assessor guide](ASSESSOR.md). In the 100-hour program, the one-hour evidence clinic replaces Milestone 1 buffer recap and the two-hour tabletop replaces Milestone 4 generic upgrade practice. The full functions/TLS lab is a two-hour extension unless explicitly substituted for an implementation exercise.

Primary references: [NIST FIPS 203](https://csrc.nist.gov/pubs/fips/203/final), [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final), [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final), [IR 8547](https://csrc.nist.gov/pubs/ir/8547/final), [OpenSSL operations](https://docs.openssl.org/3.6/man1/openssl-pkeyutl/), [OpenSSL TLS groups](https://docs.openssl.org/3.6/man3/SSL_CONF_cmd/).
