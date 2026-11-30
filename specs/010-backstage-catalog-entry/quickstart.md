# Quickstart: Validating the Catalog Entry

**Date**: 2026-11-29 | **Spec**: `specs/010-backstage-catalog-entry/spec.md`

How to prove the feature works. As for feature 009, nothing is tested against a remote
repository or a live Backstage. The rules are proved by unit tests against the stand-in for
GitHub. What cannot be known without GitHub and Backstage is looked at on the first real
publication, in scenario C.

Record the result of each scenario at the end of this file when it is run.

## Prerequisites

- `pipenv install --dev`
- For B and C: feature 009 set up (its quickstart, scenario B), and the right to change the
  organisation's Backstage configuration.

## A. Unit tests (no AWS, no Slack, no GitHub, no Backstage)

```bash
pipenv run test-unit
```

Expected: every test passes, including those of features 001 to 009 (SC-012).

## B. Tell Backstage where to look (US6; SC-010)

From `docs/handbook/11-publishing-to-github.md` alone:

1. Add the discovery provider for `/docs/threat-model/catalog-info.yaml` to Backstage's
   configuration, beside the one for specs, and deploy Backstage.

Expected: nothing visible yet. Note anything the handbook left out.

## C. The first real publication with an entry

Not a trial: the first time a real session's model is published to a repository whose root
`catalog-info.yaml` describes a component. Look at these, and record the open items in
`research.md`:

| Look at | Open item | If it is not so |
|---|---|---|
| The pull request changes two files: `docs/threat-model/index.md` and `docs/threat-model/catalog-info.yaml`. | | A defect. |
| The entry's owner, system and component are the repository's own. | | A defect. |
| STRIDEr's reply and the pull request's description say that a catalog entry is included. | | A defect. |
| After the merge, and up to 30 minutes, the model is listed in Backstage as a Resource of type `doc-threat-model`, and on its component's page. | O1, O3 | See those items. |
| Its Docs tab shows the model. | O2 | See O2. The link to GitHub still works. |
| The agent's log record has `publicationCatalogEntry` and nothing of the entry. | | A defect. |

Later, as they happen in use, note: publishing again after a change (the entry's date last
published moves); and a repository with no root catalog file (the model alone, with the
reason said).

## D. What features 001 to 009 still do (SC-012)

Run feature 008's quickstart scenario C (the fixed session). Expected: unchanged. The fixed
session does not publish.

## Results

| Scenario | Date | Result | Notes |
|---|---|---|---|
| A | 2026-11-29 | 1,348 passed | Before this feature: 1,185 (T001). `sam validate --lint` passes. Run on the feature branch, before the merge. |
| B | | | |
| C | | | |
| D | | | |
