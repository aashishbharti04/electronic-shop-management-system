# Legacy (v1) — Original Source

This folder preserves the **original, unmodified** Electronic Shop Management
System exactly as it was first written, for historical and educational
reference. **It is not used by the v2 application** and is intentionally
excluded from packaging.

> ⚠️ **Do not run the legacy scripts in any real environment.** They contain
> known critical issues that v2 fixes:
> - SQL injection (string-concatenated queries)
> - Plaintext integer passwords
> - Hard-coded database credentials and admin password
> - `import elecshop` / `import purchase` used as control-flow recursion
>
> See [`../CHANGELOG.md`](../CHANGELOG.md) and
> [`../docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md) for the full before/after.

The original setup required running, in order:
`database creation.py` → `table.py` → `products.py` → `elecshop.py`.

In v2 this is a single command: `python -m elecshop --init-db`.
