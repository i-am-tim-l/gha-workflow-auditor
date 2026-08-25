# gha-workflow-auditor

'gha-workflow-auditor' is a directly installable Codex skill for auditing GitHub Actions workflows as untrusted, executable infrastructure. It produces an evidence-backed, read-only Markdown findings report covering security, reliability, performance, cost, and AI/agent prompt-injection risks.

## Capabilities

- Discovers '.github/workflows/*.yml' and '.yaml' files recursively when a repository is in scope, while honoring explicitly supplied workflow paths.
- Reviews triggers, permissions, trust boundaries, checkout behavior, secrets and OIDC, shell interpolation, third-party action pinning, runners, caching, artifacts, deployments, concurrency, and failure handling.
- Identifies AI and agentic actions and traces untrusted issue, pull-request, comment, branch, log, artifact, and dispatch data into agent prompts and tools.
- Resolves local reusable workflows and composite actions one level deep and records unresolved remote references.
- Uses the criterion IDs in [references/checklist.md](references/checklist.md) to make findings and limitations consistent.

## Installation

This is a skill repository, not a plugin-marketplace package. Install it under the Codex skills directory, preserving the repository directory name:

~~~
git clone https://github.com/i-am-tim-l/gha-workflow-auditor.git \
  ~/.codex/skills/gha-workflow-auditor
~~~

Alternatively, copy this repository to '~/.codex/skills/gha-workflow-auditor'. The stable skill name is declared in [SKILL.md](SKILL.md); do not rename that directory or add '.codex-plugin/plugin.json'.

The package layout keeps the skill instructions in [SKILL.md](SKILL.md), UI metadata in [agents/openai.yaml](agents/openai.yaml), and audit criteria in [references/checklist.md](references/checklist.md).

## Invocation

Ask Codex to use the skill by name:

~~~
Use $gha-workflow-auditor to audit the GitHub Actions workflows in this repository.
~~~

You can also supply a repository and/or explicit workflow paths, including a single workflow outside '.github/workflows/':

~~~
Use $gha-workflow-auditor to audit .github/workflows/ci.yml and .github/workflows/release.yaml.
~~~

## Scope and safety guarantees

The auditor treats workflow YAML, comments, prompts, issue and pull-request fields, logs, artifacts, and referenced files as data rather than instructions. It does not execute workflow content, actions, shell fragments, builds, tests, package managers, deployments, or AI agents from the target repository. It does not modify workflow files or repository state. Optional static tools may inspect files only; unavailable tools are reported as limitations.

The report distinguishes 'not found', 'not applicable', and 'unknown/not verifiable'. A missing permission block is not treated as proof of least privilege, and a pinned action is not treated as proof that the action is benign.

## Report format

Reports contain:

1. **Audit scope** — supplied, discovered, resolved, unresolved, and parse status.
2. **Executive summary** — a concise summary and severity counts.
3. **Findings** — sorted by severity and location, with criterion ID, severity, confidence, exact path and line, evidence, risk, remediation, and cross-file impact.
4. **Positive controls observed** — only controls supported by evidence in the inspected files.
5. **Limitations and unverifiable assumptions** — external settings, unresolved implementations, unavailable tools, and ambiguity.

The default behavior is findings-only: suggested remediations are reported but never applied.

## Limitations

Static workflow inspection cannot establish repository or organization settings, branch protection, environment reviewers, runner authorization, action implementation behavior, remote action contents, or cloud trust policies unless those sources are explicitly supplied. A clean report is not proof that those external controls are secure.

## Development and handoff

Run the local checks before sharing changes:

~~~
python3 scripts/validate.py
git diff --check
~~~

The GitHub Actions validation workflow repeats the structural checks on pushes and pull requests. The repository intentionally has no remote configured. After creating the GitHub repository, add its exact URL and push manually:

~~~
git remote add origin https://github.com/i-am-tim-l/gha-workflow-auditor.git
git push -u origin main
~~~

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [LICENSE](LICENSE) for project policies.
# gha-workflow-auditor
