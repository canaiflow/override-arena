# Security Engineering Baseline

This document describes the security controls for Override Arena and separates repository automation from controls that must be enabled in GitHub settings.

## Scope and trust boundaries

Override Arena is a local simulation harness. The repository states that it uses synthetic scenarios and does not require credentials or personal data. The CI pipeline must preserve that boundary.

In scope:

- Python source and regression tests in this repository.
- GitHub Actions workflow files and their permissions.
- Third-party Actions and their immutable references.
- Dependencies and repository supply-chain posture.
- The integrity and traceability of code changes.

Out of scope for this repository pipeline:

- The security of the developer's Mac or other endpoints.
- Cloud accounts, IONOS, production hosts, DNS, firewalls, or deployed services.
- Runtime security of infrastructure not represented in this repository.
- A claim that CodeQL, Scorecard, or an LLM review proves the software is vulnerability-free.

## Controls implemented by this branch

These controls become active only after this branch is reviewed and merged:

1. **Least-privilege CI** — workflow-level permissions default to empty; jobs declare their own minimum token scopes.
2. **No persistent checkout credential** — checkout uses `persist-credentials: false`.
3. **Untrusted pull-request boundary** — the security workflow uses `pull_request`, not `pull_request_target`; it does not expose repository secrets to PR code.
4. **Immutable Actions references** — third-party Actions are pinned to full commit SHAs, with release tags recorded as comments.
5. **Python regression checks** — compile checks and the repository's existing test functions run without installing additional packages.
6. **CodeQL** — Python analysis uses the `security-extended` query suite.
7. **Zizmor** — workflow files are audited for dangerous triggers, unsafe interpolation, excessive permissions, unpinned Actions, and related CI/CD risks.
8. **OpenSSF Scorecard** — scheduled and main-branch scans produce SARIF findings for GitHub code scanning.
9. **Dependabot** — GitHub Actions references are checked weekly for updates.

## Required GitHub settings (not changed by this branch)

The connected GitHub integration can create repository branches and files, but it does not expose organization creation, enterprise security configuration, repository ruleset mutation, or secret-protection settings. Configure these separately in GitHub:

### Protect the `main` branch

Create an active repository ruleset targeting `main`:

- Require a pull request before merging.
- Require the `tests`, `codeql`, and `zizmor` status checks.
- Block force pushes and branch deletion.
- Do not allow ordinary workflows to bypass the rules.
- Keep the bypass list empty unless a documented recovery process requires an exception.

This repository is currently observed to have no classic branch protection on `main`. Do not treat this document or the CI workflow as branch protection until the ruleset is active.

### Restrict GitHub Actions

- Set default workflow token permissions to read-only.
- Restrict Actions to an explicit allowlist of trusted publishers.
- Require full-length commit-SHA references for Actions where the setting is available.
- Review workflow changes as security-sensitive code.
- Do not use self-hosted runners for untrusted pull requests.

### Lock the complete workflow dependency graph

The workflows in this branch pin their direct Action references to full commit SHAs. This does **not** lock transitive dependencies (Actions used internally by those Actions). GitHub Enterprise Cloud supports a generated workflow dependency lockfile for that purpose.

After GitHub Actions runners are available:

```bash
gh extension install github/gh-actions-lock
gh actions-lock
gh actions-lock --verify
```

Review the complete diff. The extension generates `.github/workflows/actions.lock` and may rewrite workflow references to the exact version tags that were resolved. **Never edit `actions.lock` manually.** Commit the generated lockfile and workflow changes together.

Pilot the Enterprise **Require lockfile** policy in **Evaluate** mode for the onboarded workflows. Check Policy insights and verify every targeted workflow before switching the policy to **Active**. Do not activate it while any targeted workflow remains un-onboarded: GitHub blocks those workflow runs. Dependabot can keep onboarded lockfile entries current.

Reusable workflows called from other repositories need their own lockfiles in their source repositories; this repository's lockfile cannot lock their transitive dependencies.

### Enable repository security features

In **Settings → Code security and analysis**, review and enable the supported options:

- Secret scanning.
- Push protection.
- Code scanning.
- Dependabot alerts.
- Dependabot security updates.

Availability depends on repository visibility, ownership, and the applicable GitHub plan. Confirm the effective state in the repository's Security tab.

### Deployment credentials

This repository does not currently define a deployment workflow. If deployment is added later:

- Prefer OIDC federation and short-lived cloud credentials.
- Bind cloud trust to the exact repository, branch or protected environment, and workflow identity.
- Never grant deployment permissions to pull-request jobs.
- Use protected environments for production.
- Verify artifact attestations before distributing release artifacts.

## Operating procedure

1. Review every Dependabot and security PR.
2. Treat High/Critical findings as release blockers until triaged.
3. Record accepted risks with owner, rationale, compensating control, and expiry date.
4. Re-run checks after every workflow change.
5. Re-check the Actions allowlist, rulesets, and security settings quarterly.
6. Verify provenance before distributing release binaries or packages.

## External references

- GitHub secure use reference: https://docs.github.com/en/actions/reference/security/secure-use
- GitHub supply-chain build security: https://docs.github.com/en/code-security/tutorials/implement-supply-chain-best-practices/securing-builds
- OWASP GitHub Actions Security Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/GitHub_Actions_Security_Cheat_Sheet.html
- OpenSSF Scorecard: https://github.com/ossf/scorecard
- zizmor: https://docs.zizmor.sh/
