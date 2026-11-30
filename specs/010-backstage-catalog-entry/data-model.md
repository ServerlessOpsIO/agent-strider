# Data Model: STRIDEr Records a Published Threat Model in the Backstage Catalog

**Date**: 2026-11-29 | **Spec**: `specs/010-backstage-catalog-entry/spec.md`

There is still no database. This feature reads one file of the target repository, writes
one more file to it, and adds two fields to a publication in feature 009's session record.

Nothing read from a repository's catalog file, and no part of an entry, is ever logged
(FR-031).

## The repository's component

Read from `catalog-info.yaml` at the root of the target repository, on its default branch
(`research.md`, Decision 2). Never kept: it is read afresh for each publication (FR-023).

| Value | From | Rule, checked before use |
|-------|------|--------------------------|
| `name` | `metadata.name` | Required. "1 to 63 characters, sequences of [a-z0-9A-Z] possibly separated by one of [-_.]". With `-threat-model` added it must still be at most 63. |
| `namespace` | `metadata.namespace` | Optional; `default` when absent. "Sequences of [a-zA-Z0-9] possibly separated by -, at most 63 characters". |
| `owner` | `spec.owner` | Required. An entity reference, `[<kind>:][<namespace>/]<name>`: a kind of letters only, a namespace and a name by the rules above. |
| `system` | `spec.system` | Optional. An entity reference by the same rule. |

Limits on the file: at most 100,000 characters; at most 50 entities looked at; read with a
loader that builds only plain data. A value that is not a string is not allowed.

**Which component**: the only entity of kind Component in the file; or, of several, the one
whose name equals the repository's name without regard to case; otherwise none.

## The catalog entry

One file, `catalog-info.yaml`, in the model's folder. Its content is fixed by
`contracts/catalog-entry.md`. What varies:

| Part | From |
|------|------|
| name, namespace, owner, system, the component it depends on | The repository's component |
| title | The session's system name, on one line, cut to 60 characters |
| description | The system's name and the day the session started (`startedOn`) |
| repository and default branch, in the annotations and the link | GitHub, at the time of publishing |
| date last published | Today when this publication writes the model; else the date in STRIDEr's earlier entry; else the date in the Date line of the model on the default branch; else today (`research.md`, Decision 5) |

### What is already at the entry's place

Read on the default branch, and on STRIDEr's branch when its pull request is open.

| What is there | What follows |
|---------------|--------------|
| Nothing | The entry is added. |
| A file that is exactly one entity, of kind Resource and type `doc-threat-model` | It is STRIDEr's, whoever last edited it. Replaced whole when it differs, the date last published aside. |
| Anything else, a folder included | Left alone. No entry: reason `not_mine`. |

## Whether an entry is written

Decided in this order. The first that applies gives the reason.

| # | Case | Reason |
|---|------|--------|
| 1 | The model's path is not the default path | `not_default_path` |
| 2 | The root catalog file could not be read, for a fault | `fault` |
| 3 | There is no root catalog file | `no_catalog_file` |
| 4 | It is too large, is not valid, or is not a catalog file | `not_understood` |
| 5 | It has no component, or several and none named as the repository | `no_component` |
| 6 | The component has no owner, or a value is not allowed, or the entry's name would be too long | `not_allowed` |
| 7 | A file that is not STRIDEr's is at the entry's place | `not_mine` |
| 8 | The entry could not be written, for a fault | `fault` |
| | Otherwise | An entry is written, or is already as it should be |

In every case the model is published as feature 009 publishes it (FR-018). When STRIDEr's
earlier entry is at the place and a reason applies, the earlier entry is left exactly as it
is (FR-022).

## Added to a publication

Feature 009's publication (`specs/009-publish-to-github/data-model.md`) gains:

| Field | Type | Rules |
|-------|------|-------|
| `catalogEntry` | `included`, or a reason from the table above | How the entry stood when last published. |
| `catalogEntryKept` | boolean | True when STRIDEr's earlier entry was there and was left as it is, because a reason applied. |

A record written before this feature reads as having neither.

## Outcomes

Feature 009's outcomes are unchanged, with these meanings widened:

| Outcome | Meaning now |
|---------|-------------|
| `opened` | A new pull request was opened, with the model and, where one could be made, its entry. |
| `added` | A commit was added to this session's open pull request: the model, the entry, or both. |
| `unchanged` | Neither the model nor the entry would change. Nothing was written. |

## Log record

The agent's record for a request gains, when a publication was attempted and got as far as
deciding about an entry:

| Field | Value |
|-------|-------|
| `publicationCatalogEntry` | `included`, or the reason's key. |

Nothing from the repository's catalog file, and no part of the entry.

## Settings

| Name | Value |
|------|-------|
| The default path | `docs/threat-model/index.md` (was `docs/threat-models/index.md`) |
| The entry's place | `docs/threat-model/catalog-info.yaml` |
| The repository's catalog file | `catalog-info.yaml` at the root, on the default branch |

No new stack parameter, secret or permission.
