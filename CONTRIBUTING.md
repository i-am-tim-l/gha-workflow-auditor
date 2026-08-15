# Contributing

Thanks for helping improve 'gha-workflow-auditor'.

## Scope

Keep this repository a directly installable skill. Preserve the public skill name 'gha-workflow-auditor', the read-only audit boundary, the Markdown report contract, and the criterion IDs in references/checklist.md. Do not add '.codex-plugin/plugin.json' or workflow behavior that executes target-repository content.

## Changes

- Keep findings evidence-backed and avoid treating absent controls as proof of safety.
- Update the checklist when adding or changing a criterion, including its false-positive guidance and remediation pattern.
- Keep documentation and agents/openai.yaml aligned with SKILL.md.
- Pin third-party GitHub Actions to full commit SHAs and explain intentional exceptions.
- Do not include credentials, private keys, personal data, generated artifacts, or target-repository workflow files in this repository.

## Validation

From the repository root, run:

~~~
python3 scripts/validate.py
git diff --check
~~~

Pull requests should describe the behavior or documentation change and include the validation output. Changes to the skill’s audit boundary or report contract should include corresponding documentation and checklist updates.

## Review expectations

Reviewers will check scope, read-only behavior, metadata consistency, referenced files, YAML validity, action immutability, and accidental secret or placeholder content. Keep commits focused and avoid unrelated formatting churn.
