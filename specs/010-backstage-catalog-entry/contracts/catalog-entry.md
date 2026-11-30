# Contract: the catalog entry, and what is said about it

**Date**: 2026-11-29 | **Spec**: `specs/010-backstage-catalog-entry/spec.md`

Everything here is laid out by the program. The model that drives STRIDEr writes none of
it, and supplies nothing to it. Unit tests check each part against this file.

## The file

`docs/threat-model/catalog-info.yaml`, beside `docs/threat-model/index.md`.

```yaml
apiVersion: backstage.io/v1alpha1
kind: Resource
metadata:
  name: "{component}-threat-model"
  namespace: "{namespace}"
  title: "Threat model: {system}"
  description: "STRIDE threat model of {system}, from a session on {session started}"
  annotations:
    github.com/project-slug: "{organisation}/{repository}"
    backstage.io/source-location: "url:https://github.com/{organisation}/{repository}/tree/{default branch}/docs/threat-model/"
    backstage.io/techdocs-ref: "dir:."
    serverlessops.io/threat-model-published: "{date last published}"
  tags:
    - threat-model
    - stride
  links:
    - url: "https://github.com/{organisation}/{repository}/blob/{default branch}/docs/threat-model/index.md"
      title: "Threat model"
      icon: docs
spec:
  type: doc-threat-model
  owner: "{owner}"
  system: "{system reference}"
  dependsOn:
    - "component:{namespace}/{component}"
```

- The `namespace` line is left out when the component's namespace is `default`.
- The `system` line under `spec` is left out when the component has no system.
- `{owner}` and `{system reference}` are as the component gives them. One written without
  a namespace is given the component's when that is not `default`.
- `{system}` is the session's system name on one line, cut to 60 characters.
- Every value in braces is written as a double-quoted string, escaped so that nothing in it
  can end the string or start another line.
- Dates are `YYYY-MM-DD`.
- Nothing else is in the file: no participant's name, no count, nothing from the
  facilitator's notes, no link to Slack (FR-011).

## The commit

| | |
|---|---|
| Message, new entry | `Add catalog entry: {system}` |
| Message, replaced entry | `Update catalog entry: {system}` |
| Author and committer | Not given, as for the model's commit. |

It follows the model's commit when both are written.

## The pull request's description

Feature 009's description gains one line, after "The model is at …":

| When | The line |
|------|----------|
| An entry is in the pull request | ``A Backstage catalog entry for it is at `docs/threat-model/catalog-info.yaml`.`` |
| Otherwise | `No Backstage catalog entry is included.` |

No reason is given there (FR-028). When the pull request changes the entry alone, because
the default branch already holds the model, the line "The model is at …" is followed by:
`The model itself is unchanged.` The title is the same, and the one commit is the entry's.

## What STRIDEr is told to say

The tool's answer to a publication gives the model that drives STRIDEr one of these to say,
with the link.

| Reason | What it is told |
|--------|-----------------|
| An entry was written, or was already as it should be | A Backstage catalog entry is included in the pull request, and the model will appear in the catalog under its component after the merge. |
| `not_default_path` | No catalog entry was added: one is added only when the model is at the default path. |
| `no_catalog_file` | No catalog entry was added: the repository has no `catalog-info.yaml` at its root. |
| `not_understood` | No catalog entry was added: the repository's `catalog-info.yaml` could not be understood. |
| `no_component` | No catalog entry was added: the repository's `catalog-info.yaml` describes no component, or several and none with the repository's name. |
| `not_allowed` | No catalog entry was added: the repository's component has no owner, or a name Backstage would not accept. |
| `not_mine` | No catalog entry was added: a file STRIDEr did not write is already at `docs/threat-model/catalog-info.yaml`, and it was left alone. |
| `fault` | The catalog entry could not be made this time. Publishing again will try again. |

When STRIDEr's earlier entry is there and a reason applies, the sentence ends: the earlier
catalog entry was left as it is and was not brought up to date.

No sentence holds anything read from the repository's catalog file.

## The offer

When a finish tells STRIDEr to offer a pull request (feature 009), the instruction adds:
say that a Backstage catalog entry is added with the model where the repository has a
component.

## What code cannot enforce

Not tested. Seen in use, by a person reading the conversation:

- That STRIDEr says the reason as given and adds nothing to it.
- That, asked to leave the entry out, it says it cannot and that a reviewer can remove the
  file (FR-035).
- That, asked to change the entry's owner or to register the model in Backstage, it says it
  does neither.

## What Backstage must be told

Not part of this feature's code. For each organisation whose repositories models are
published to, a discovery provider beside the one for specs:

```yaml
catalogPath: '/docs/threat-model/catalog-info.yaml'
filters:
  branch: 'main'
```
