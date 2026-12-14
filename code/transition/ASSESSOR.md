# Assessor guide

Refresh primary sources before delivery. Require learner reasoning and evidence, not just a successful script run. Score technical distinctions 30%, evidence and uncertainty 25%, migration completeness 25%, and reproducibility 20%. Pass at 70% **and** every critical gate below.

## Evidence worksheet: example reasoning

| Source/event | Evidence class | Established conclusion | Unsupported inference |
| --- | --- | --- | --- |
| CIRG, 30 Nov 2026 | Expert assessment of public research | Asymptotic structured-lattice quantum attack, impractical at deployed parameters | ML-KEM or ML-DSA is practically broken |
| Google, 30 Mar 2026 | Architecture-dependent resource estimate | Concrete circuit/resource requirements under stated assumptions | A present machine has stolen funds or a fixed attack date is known |
| ONCD/NSA/CISA, 2 Dec 2026 | Official statement on disclosed discoveries | Some deployed cryptography affected; no immediate widespread threat assessed | A named algorithm or parameter is publicly proven broken |

A complete ledger adds publication/access date, exact target, classical/quantum model, costs and omitted assumptions, reproducibility, independent assessment, and unknowns. An alternative interpretation needs supporting evidence. The model's qubit overhead and depth inputs are hypothetical; multiplying count by clock time is not a full fault-tolerant resource estimate. A positive protection-plus-migration margin indicates scenario urgency, not an attack prediction.

## Functions and TLS

Require the exact OpenSSL build, algorithm identifiers, agreement and negative-test evidence. Damaged same-length ML-KEM ciphertext should yield a different 32-byte fallback secret in this exercise; the test must not require a visible exception. Short or malformed encodings are a different input class. For signatures, altered messages and unrelated keys must fail. Sizes must distinguish ciphertext, signatures, and SPKI DER public keys.

A correct TLS report identifies X25519MLKEM768 as the negotiated group, independently verifies peer identity, and records the classical certificate signature. A classical-only peer fails under the server's required-hybrid policy. Merely printing TLS 1.3 or AES-256 fails the gate. Local success does not establish anything about production or every intermediary.

## Custody tabletop: sample reasoning

Firmware has a long replacement lead time and enables other assets; start vendor and recovery planning early. The backup has a long confidentiality lifetime; investigate earlier copied wrappers rather than promising that rewrapping erases historical exposure. The edge can be a service canary if identity validation and group evidence pass. The signer requires HSM support and network-compatible rules; the bridge adds governance and committee dependencies. Other well-supported orders are acceptable.

A complete memo names owners, evidence gates, a staged rollout, and tested recovery. If no rollback meets the floor, define isolation or a controlled pause and its authority. Distinguish exposure assessment from evidence of active exploitation. An unknown algorithm in an advisory remains unknown.

Critical gates:

- Distinguish KEMs, signatures, and bulk encryption.
- Do not invent affected algorithms, practical attacks, probabilities, or dates.
- Explain why rotation within a broken primitive is insufficient.
- Prevent silent fallback below the required policy.
- Identify consensus/governance dependencies separately from local configuration.

Additional review questions: why does classical forward secrecy not solve future discrete-log recovery from a recorded exchange; why can an offline device still have a publicly exposed signing assumption; and why are a reduced-round attack and a full-cipher break different claims?
