# GHA workflow audit checklist

Use these IDs when reporting findings. The first 30 (`W1`–`W3`, `J1`–`J11`, `S1`–`S15`, and `P1`) preserve the criterion IDs from the supplied checklist study. The additional IDs make the requested security, agentic-action, reliability, and cost coverage explicit. A criterion can be `pass`, `finding`, `not applicable`, or `unknown`; `unknown` is not a pass.

## Study baseline: 30 criteria

Detection guidance, false-positive notes, and remediation patterns are intentionally compact. Apply the criterion to the workflow’s actual purpose and record evidence before deciding.

| ID | Criterion and detection guidance | False-positive note | Remediation pattern |
| --- | --- | --- | --- |
| W1 | Failure handling and notification: inspect status propagation, `failure()`/`always()`, and alerts. | A caller or external monitor may provide notification; mark unknown unless visible. | Add explicit failure reporting and preserve failed status. |
| W2 | Supported runner environment: inspect `runs-on` labels and documented platform assumptions. | A custom label may be valid in the organization but is not verifiable locally. | Use documented GitHub-hosted or governed custom labels and state prerequisites. |
| W3 | Workflow security and maintainability: assess least privilege, trust boundaries, pinning, and clarity together. | Do not turn one narrow weakness into a duplicate of every subcriterion. | Apply the more specific security or maintainability finding and use W3 for residual risk. |
| J1 | Job names clear and unique: inspect `name` and job IDs. | An ID can be clear even when optional display `name` is absent. | Add stable, descriptive names. |
| J2 | Jobs correctly defined in the main `jobs` block. | YAML parser warnings can be caused by unusual but valid syntax. | Validate syntax and keep job definitions under `jobs`. |
| J3 | Runner debug logging available for diagnosis. | Debug logging may be controlled by repository settings, not YAML. | Add documented debug guidance or guarded diagnostics without exposing secrets. |
| J4 | Runner fits the job: OS, architecture, tools, and trust level match. | Do not flag a valid platform-specific matrix merely for being specialized. | Select the narrowest supported runner and isolate untrusted work. |
| J5 | Jobs modularly separate setup, test, build, and deploy responsibilities. | A small one-job workflow may be clearer and safer. | Split only where separation improves permissions, reuse, or failure isolation. |
| J6 | Jobs isolated to prevent unintended side effects. | Shared artifacts or `needs` are intentional when bounded and documented. | Use explicit outputs/artifacts, separate permissions, and clean workspaces. |
| J7 | Dependencies/tools cached effectively across jobs. | Do not require caching for tiny or non-repeatable workloads. | Cache from lockfiles with explicit paths and restore behavior. |
| J8 | Cache strategy portable across environments. | OS/architecture-specific caches can be correct when keys distinguish them. | Include runner and dependency dimensions in keys; avoid host-specific state. |
| J9 | Parallelism optimized and validated. | Serial jobs can be required by dependency or deployment ordering. | Use `needs`, matrix, `fail-fast`, and `max-parallel` intentionally. |
| J10 | Caching used where it materially reduces build time. | A cache action alone is not evidence of an effective cache. | Measure or reason about hit paths, key stability, and invalidation. |
| J11 | Unauthorized runners not used. | Local files cannot establish runner-group authorization or org policy. | Restrict labels/groups; never expose persistent self-hosted runners to untrusted code. |
| S1 | Complex `run` commands split for clarity. | A short atomic command need not be split. | Use named steps with narrow responsibilities. |
| S2 | Build/deploy commands split with error handling and caching. | A purpose-built action may encapsulate these controls. | Separate build, test, publish, and deploy; preserve failures and cache safely. |
| S3 | Inputs validated or sanitized. | Fixed literals and typed action inputs need less validation. | Validate format, allowlist values, and pass data via safe env/arguments. |
| S4 | User/platform parameters validated. | GitHub’s constrained event fields are not automatically safe in shells. | Reject unexpected refs, environments, regions, and versions. |
| S5 | Boot JDK/platform inputs validated. | Not applicable when no JDK/bootstrap input exists. | Allowlist toolchain values and pin setup versions. |
| S6 | Validation checks not disabled without justification. | A narrowly scoped `continue-on-error` can be intentional. | Remove bypasses or document bounded, non-security-critical exceptions. |
| S7 | Step diagnostics are clear and safe. | Debug output must not expose secrets or untrusted log content. | Add guarded diagnostics and redact sensitive values. |
| S8 | CLI failures detected and reported. | Commands that intentionally tolerate a nonzero status need a visible reason. | Use `set -euo pipefail` where appropriate, check exit codes, and avoid masking. |
| S9 | Repository-specific conditions avoided or configurable. | Release policy may legitimately be repository-specific. | Parameterize supported variants and document unavoidable exceptions. |
| S10 | Weak file-change detection avoided. | `git status` can be a human-facing diagnostic, not a gate. | Use explicit paths, `git diff --exit-code`, or platform outputs. |
| S11 | Conditional jobs use native strategies/matrix filters. | Complex conditions can be necessary for event-specific security gates. | Prefer `if`, matrix `include/exclude`, and typed inputs over shell branching. |
| S12 | Conditional expressions documented and maintainable. | A self-explanatory simple condition needs little prose. | Name conditions, group them, and explain security-sensitive branches. |
| S13 | Third-party actions pinned to full commit SHAs. | GitHub-owned action policy may differ, but a tag remains mutable. | Pin to a verified full SHA and update through review automation. |
| S14 | Reusable/third-party actions maintained at stable versions. | “Latest” cannot be established from a static file. | Track releases, review changelogs, and update immutable pins. |
| S15 | Dedicated static/dynamic security analysis present where appropriate. | Not every utility workflow needs a full scanner. | Add action/workflow scanning and security tests to relevant pipelines. |
| P1 | Secrets stored securely and not hardcoded. | A string named like a secret is not proof of exposure; show its source and sink. | Use GitHub secrets/environments or short-lived OIDC; scope and redact. |

## Security and trust-boundary overlay

| ID | Detection guidance | False-positive note | Remediation pattern |
| --- | --- | --- | --- |
| SEC-PRIV-01 | Find missing/broad `permissions`, `write-all`, job write scopes, or unjustified `id-token: write`. | An omitted block inherits repository/org defaults; report unknown effective scope, not automatic criticality. | Set workflow `permissions: {}` and grant only required job scopes. |
| SEC-TRIG-01 | Flag privileged triggers, especially `pull_request_target`, `workflow_run`, issue/comment/review events, and fork paths. | Some label/comment bots need privileged context; inspect whether they check out or execute attacker code. | Split untrusted tests from a minimal privileged publisher/labeler workflow. |
| SEC-TRIG-02 | Trace fork PR data/code into secrets, writes, caches, artifacts, or privileged runners. | A read-only GitHub-hosted job with no secrets may be an intentional safe boundary. | Use read-only `pull_request` for untrusted code and explicit approvals for privilege. |
| SEC-CHECKOUT-01 | Check PR-head refs, `ref`, `repository`, submodules, and `persist-credentials`. | Checking out a known base SHA for metadata is different from executing PR code. | Check out trusted refs in privileged jobs; set `persist-credentials: false` unless needed. |
| SEC-SHELL-01 | Find direct `${{ github.* }}`, event fields, inputs, outputs, or file data inside `run:` and unsafe env-file writes. | Context values used as non-shell action inputs may be data-safe but still need trust analysis. | Pass values through env, validate/allowlist, quote safely, and avoid command substitution. |
| SEC-ACTION-01 | Find mutable third-party refs, local action changes, and unresolved remote implementations. | A full SHA proves immutability, not that the action is benign or maintained. | Verify owner/repository/commit, pin, review code, and update deliberately. |
| SEC-SECRET-01 | Trace secrets through env, args, logs, outputs, artifacts, caches, and agent prompts. | GitHub masking is not a guarantee against transformation or exfiltration. | Minimize scope, use step-level env, redact, and never print or upload secrets. |
| SEC-OIDC-01 | For cloud/publishing auth, identify long-lived credentials and whether OIDC claims/permissions are constrained. | OIDC is not automatically safe if trust policies accept any repository/ref. | Use short-lived OIDC with exact subject/audience/ref/environment conditions. |
| SEC-RUNNER-01 | Flag persistent/self-hosted runners reachable by public or fork-triggered jobs. | Runner authorization is partly a repository/org setting and may be unknown. | Use GitHub-hosted or ephemeral isolated runners and restricted groups/egress. |
| SEC-DEPLOY-01 | Check production environment, approvals, branch/tag restrictions, concurrency, and rollback/duplicate deployment paths. | A workflow may intentionally deploy only to a noncritical preview environment. | Require environment reviewers and protected refs; serialize deployments. |
| SEC-ARTIFACT-01 | Trace untrusted uploads/downloads, broad paths, extraction into workspace, and `workflow_run` artifact use. | A signed/hashed artifact with verified provenance is materially different. | Use narrow paths, isolated extraction, provenance/integrity checks, and least privilege. |
| SEC-CACHE-01 | Inspect cache keys, restore prefixes, sensitive paths, default-branch writes, and untrusted-to-privileged reuse. | Cache misses and branch/OS-specific keys are not issues by themselves. | Never cache secrets; scope keys by trust/ref/platform and isolate privileged jobs. |

## Agentic-action and prompt-injection overlay

| ID | Detection guidance | False-positive note | Remediation pattern |
| --- | --- | --- | --- |
| AI-DISC-01 | Identify known AI actions and local wrappers in steps or reusable workflows; capture version and source. | A generic action named “ai” is not enough; inspect its local implementation when available. | Treat unknown wrappers as unresolved and restrict their authority until reviewed. |
| AI-INPUT-01 | Trace issue/PR/comment/branch/commit/dispatch/log/artifact data into prompt fields or agent-readable env. | User text can be intentionally summarized, but the trust boundary and sanitization must be visible. | Separate untrusted context, constrain instructions/tools, and require review before writes. |
| AI-INPUT-02 | Detect direct event expressions in prompts and env-var intermediary flows. | An expression containing a constant or trusted owner value is not equivalent to free-form user text. | Use explicit data channels, validation, length limits, and a fixed system policy. |
| AI-AUTH-01 | Check token/secrets, write permissions, network, checkout, filesystem, tool allowlists, sandbox mode, and wildcard user/bot allowlists. | A write permission can be justified for a narrowly scoped bot, but evidence must show why. | Use read-only tokens, least-privilege tools, isolated workspaces, exact actor allowlists, and approvals. |
| AI-AUTH-02 | Flag `danger-full-access`, `Bash(*)`, `--yolo`, unsafe safety modes, broad tool patterns, or unrestricted shells. | A cited option in a comment is not active configuration; locate the actual input. | Replace with explicit read-only allowlists and a bounded workspace/network policy. |
| AI-OUTPUT-01 | Find AI output flowing into `eval`, `exec`, `$()`, scripts, env/path files, commits, releases, deployments, or workflow dispatch. | Displaying an answer or writing a review comment is lower risk than executing it. | Parse a strict schema, allowlist operations, escape data, and require independent approval. |
| AI-FLOW-01 | Check `gh issue/pr/api`, log retrieval, file globbing, or prompt instructions that fetch attacker-controlled content at runtime. | Fetching a fixed trusted issue or allowlisted repository can be safe if the identity is proven. | Pin the source, validate identity/content, cap size, and keep fetched data out of privileged tools. |

## Reliability, determinism, and cost overlay

| ID | Detection guidance | False-positive note | Remediation pattern |
| --- | --- | --- | --- |
| REL-CONC-01 | Inspect missing or overly broad `concurrency`, cancellation, deployment serialization, and rerun races. | Parallel independent test matrices may not need a shared group. | Group by workflow/ref/environment and choose cancellation behavior deliberately. |
| REL-FAIL-01 | Find masked failures, unconditional success, missing `needs`, bad `if` status functions, and absent timeout/failure notification. | `continue-on-error` can be correct for an explicitly nonblocking advisory. | Preserve status, set bounded timeouts, and report advisory behavior explicitly. |
| REL-DET-01 | Check floating action/package/tool refs, mutable branches, implicit defaults, and nondeterministic generated inputs. | Renovation automation can update pins, but the executed revision must be recorded. | Pin versions/SHAs, lock dependencies, and record provenance. |
| PERF-MATRIX-01 | Check duplicate matrix work, oversized matrices, ineffective include/exclude, `fail-fast`, and `max-parallel`. | Redundancy can be intentional for compatibility coverage; state the reason. | Reduce dimensions, share setup safely, and tune parallelism to runner capacity. |
| PERF-CACHE-01 | Check cache path/key/restore-hit alignment and whether cache use actually saves repeated work. | A cache may be deliberately disabled for security or because setup is cheap. | Use lockfile and platform keys, narrow paths, and measure hit/miss behavior. |
| PERF-TRIG-01 | Flag duplicate triggers and expensive jobs on docs-only, draft, or irrelevant changes when filtering is feasible. | Required status checks may intentionally run broadly. | Use path/branch filters and separate required checks from optional expensive analysis. |
| PERF-ARTIFACT-01 | Check broad artifact uploads, excessive retention, duplicate transfers, and oversized logs. | Release artifacts may require long retention; document policy. | Upload exact paths, set retention, compress intentionally, and avoid re-uploading build products. |

## Source links

Prefer these sources when explaining a remediation or limitation:

- [Workflow syntax](https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions)
- [Secure use reference for GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use)
- [Permissions](https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions#permissions)
- [Events that trigger workflows](https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows)
- [Secrets in GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions)
- [OIDC security hardening](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Environments for deployment](https://docs.github.com/en/actions/deployment/targeting-different-environments/using-environments-for-deployment)
- [Concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)
- [Dependency caching](https://docs.github.com/en/actions/using-workflows/caching-dependencies-to-speed-up-workflows)
- [Artifacts](https://docs.github.com/en/actions/using-workflows/storing-workflow-data-as-artifacts)
- [Reusable workflows](https://docs.github.com/en/actions/using-workflows/reusing-workflows)
- [Composite actions](https://docs.github.com/en/actions/sharing-automations/creating-actions/creating-a-composite-action)
- [How Compliant Are GitHub Actions Workflows? A Checklist-Based Study with LLM-Assisted Auditing (arXiv:2605.02091)](https://arxiv.org/abs/2605.02091) ([HTML/table](https://arxiv.org/html/2605.02091v1))
- [Trail of Bits agentic-actions-auditor](https://github.com/trailofbits/skills/blob/main/plugins/agentic-actions-auditor/skills/agentic-actions-auditor/SKILL.md) ([overview](https://trailofbits.com/skills/agentic-actions-auditor/))
