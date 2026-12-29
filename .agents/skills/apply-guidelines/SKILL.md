---
name: apply-guidelines
description: Check completed SMA Sunny Boy integration changes against this repository's guidelines and recurring mistakes. Use before handing off or landing work, and after creating a pull request.
---

# Apply guidelines

<!-- workflow: example=apply-guidelines version=2026-12-30 -->

This checks a change against the repository's own rules. It does not replace a
general code review.

## Scope

Review the full change, including staged, unstaged, and new files. Once a pull
request exists, review its whole diff against the base branch.

## Checklist

Check the change against [AGENTS.md](../../../AGENTS.md) and the items below.
Skip items the change does not touch.

- [ ] Generated files in `custom_components/sma_sunny_boy/` are not edited by
      hand. The change is in the source repository and copied with
      `scripts/vendor.py`. Only `manifest.json`, `strings.json` and
      `translations/` are maintained here.
- [ ] The manifest still has no `requirements`, because the library is
      bundled.
- [ ] `strings.json` and `translations/en.json` change together.
- [ ] Values that a model does not report stay unavailable instead of becoming
      zero, such as the battery on a PV-only inverter.
- [ ] Files in `scripts/` with a shebang keep their executable bit.
- [ ] The integration `version` is unchanged unless a release was requested,
      and nothing was tested against a live Home Assistant.

## Checks

Confirm that the checks relevant to the change passed: `ruff check .`, `ruff
format . --check` and `pytest tests`. After a vendoring change, also run
`scripts/vendor --check`: CI does not run it, and it needs the sibling
checkouts.

## Report

Report each issue with its location, observed behavior, and expected behavior.
Report in chat; do not post review comments on the pull request.

When reviewing your own work, fix issues in scope, repeat the affected checks,
and push the fixes to the pull request's branch if there is one. Mention
anything you could not verify.
