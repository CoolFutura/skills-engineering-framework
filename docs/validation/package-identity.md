# Canonical package identity — sef-package-sha256-v1

Hash a directory's complete regular-file content, independent of archive serialization, traversal order, absolute path, file permissions and modification dates. No implicit exclusions, including hidden files, maintenance, generated files or dot directories. Operational reports must reside outside the package. Empty directories are not files and do not enter this digest; do not rely on them as package requirements. All decision-relevant directory evidence and local reference resolution are restricted to ancestors of hashed files. Adding or removing an ordinary empty directory therefore cannot satisfy a reference or evidence citation.

## Byte encoding

1. Inventory every ordinary regular file; reject unsupported or ambiguous entries instead of omitting them. Relative names use "/" separators, UTF-8, NFC, and no empty, dot, dot-dot, backslash, control or drive/colon components. Reject non-NFC names rather than changing their identity; reject case-fold collisions to prevent ambiguous portable extraction. Do not normalize line endings or file contents.
2. Sort complete relative path UTF-8 bytes in unsigned lexicographic order.
3. Initialize SHA-256; append the exact ASCII domain separator SEF-PACKAGE-ID-v1 followed by a NUL byte.
4. For each file append unsigned 64-bit big-endian path byte length, path bytes, unsigned 64-bit big-endian content byte length and the exact content bytes. Append no separators or terminator. The framing is unambiguous even for empty content. The digest of the complete stream is lowercase hex.
5. Record algorithm identifier, digest, observed name/version, file count and byte count. Name/version are reported metadata, not extra hash fields; their bytes, if present in the package, already contribute to the digest. The root directory name is intentionally not hashed; it is separately checked against discovery metadata.

## Safety and failure

Use a read-only directory descriptor traversal with no-follow opens on supporting POSIX systems. Reject symbolic links (including root or ancestors), hard-linked regular files, special devices, sockets, FIFOs, mount crossings and nonportable paths; detect concurrent modifications where observable. Apply explicit resource caps (file count, per-file size, total bytes, path depth); any exceeded cap aborts identity rather than hashing a subset. A quiescent package is required; the digest attests the bytes read, not an atomic filesystem snapshot under hostile concurrent mutation. Repeat inventory before final report and reject changed content. Unsupported platform capabilities yield inconclusive identity, not a weaker silent traversal.

Archives are not executed or extracted by the Validator. Obtain a safely extracted, quiescent directory through an authorized mechanism before invoking it. Different archive encodings of the same ordinary-file tree yield the same digest. A hash is not proof of origin or release approval. No digest is stored in the package itself.
