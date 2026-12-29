# Security policy / 安全说明

## Reporting

Please report potential vulnerabilities privately using GitHub's **Security → Report a vulnerability** if the repository maintainer has enabled private vulnerability reporting. If unavailable, request a private contact channel from the maintainer without including exploit details or secrets in a public issue. Ordinary bugs and compatibility problems can be reported publicly with sanitized reproduction steps.

Include affected version, platform, reproduction in a disposable repository, impact, and redacted logs. Do not test against other users' systems without authorization.

## Trust boundary

ADEP runs local Python code as the current user and reads project handoff documents. Review source and hook configuration before installing. Global installation replaces CLAUDE.md by default and backs up previous configuration; it does not grant additional privileges or commit/push authorization.

Local hooks and state files are not tamper-proof. SHA256 binds a Git tree snapshot but is not a signature or proof of truth. For remote enforcement use independent server-side checks or protected-branch CI policies. Do not put credentials in handoff documents, which may be shared with the coding model through SessionStart. See the [installation guide](.adep/docs/installation.zh-CN.md) for recovery and limitations.

## Supported releases

The current public beta is supported on a best-effort basis. No security response SLA or stable-release support commitment is made.
