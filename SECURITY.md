# Security policy

## Responsible disclosure

Please do not publicly disclose a suspected vulnerability in this skill before maintainers have had a reasonable opportunity to investigate and release a fix.

Report security issues privately through the repository owner’s GitHub security contact or a private GitHub Security Advisory once this repository is published. Include a clear description, affected file and revision, reproduction steps, impact, and any proposed mitigation. Do not include real credentials, private workflow content, or personal data; redact them and provide a safe minimal reproduction instead.

If private reporting is not yet available, contact 'geniusaiappdeveloper' through a private GitHub channel and request a security contact. Issues and pull requests are appropriate for ordinary bugs and documentation fixes, not undisclosed vulnerabilities.

## Scope

Reports may cover unsafe changes to the auditor’s read-only boundary, prompt-injection handling, accidental credential exposure, dependency or action supply-chain risks, and validation gaps that could allow malformed or misleading skill packaging.

The auditor intentionally does not execute target workflows. Findings about a target repository’s workflow should be reported to that repository’s maintainers unless the issue is specifically caused by this skill.

## Response

Maintainers will acknowledge a private report when practicable, assess severity and affected versions, and coordinate a fix or mitigation and disclosure timeline with the reporter.
