# Security Policy

We take the security of this project seriously. Thank you for helping keep it
and its users safe.

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 2.x     | ✅        |
| 1.x (legacy) | ❌   |

## Reporting a Vulnerability

**Please do not open a public issue for security vulnerabilities.**

Instead, email **aashish@marketdoctorsonline.com** with:

- A description of the vulnerability and its impact
- Steps to reproduce (proof-of-concept if possible)
- Affected version(s) and environment

You can expect an acknowledgement within **72 hours** and a status update within
**7 days**. Once a fix is released, we are happy to credit you (unless you
prefer to remain anonymous).

## Security Practices in This Project

- **Passwords** are stored as salted **PBKDF2-HMAC-SHA256** hashes — never in plaintext.
- **All SQL** uses parameterised queries to prevent injection.
- **Secrets** (DB credentials, admin secret) are loaded from environment
  variables; `.env` is git-ignored and `.env.example` ships with placeholders.
- **Input validation** is centralised and applied before data reaches the database.
- **Stock mutations** are atomic and guarded against going negative.

## Hardening Recommendations for Deployments

- Set a strong, unique `ADMIN_SECRET`.
- Use a dedicated, least-privilege MySQL account (not `root`).
- Restrict MySQL network exposure and enable TLS where possible.
- Keep dependencies up to date (`pip install -U -r requirements.txt`).
