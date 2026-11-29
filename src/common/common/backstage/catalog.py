"""Backstage's catalog format: reading a component, and laying out an entry.

Two things are done here, and neither knows of GitHub or of sessions:

- A repository's catalog file is read for its component. What is read is data,
  never instruction: four values are taken, each is checked against what
  Backstage allows, and nothing else of the file is kept or passed on.
- A catalog entry for a document is laid out as text, line by line, so that it
  is the same every time and cannot be broken by what a value holds.

The rules are Backstage's own, from its "Descriptor Format of Catalog Entities"
and "Entity References" (specs/010-backstage-catalog-entry/research.md).

Nothing here logs. A problem is a key, and never a word of the file.
"""

import json
import re
from dataclasses import dataclass

import yaml

MAX_CHARS = 100_000
MAX_ENTITIES = 50
MAX_NAME_CHARS = 63

ENTRY_KIND = "Resource"
ENTRY_TYPE = "doc-threat-model"
ENTRY_SUFFIX = "-threat-model"
PUBLISHED = "serverlessops.io/threat-model-published"
DEFAULT_NAMESPACE = "default"

_NAME = re.compile(r"^[A-Za-z0-9]+([-_.][A-Za-z0-9]+)*$")
_NAMESPACE = re.compile(r"^[A-Za-z0-9]+(-[A-Za-z0-9]+)*$")
_KIND = re.compile(r"^[A-Za-z]+$")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_PUBLISHED_LINE = re.compile(r"^.*" + re.escape(PUBLISHED) + r".*\n?", re.MULTILINE)


class CatalogError(Exception):
    """No entry can be made. The reason is a key, and nothing of the file."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True)
class Component:
    """What is taken from a repository's own component, each value checked."""

    name: str
    namespace: str
    owner: str
    system: str  # "" when the component has none


def _is_name(value):
    return isinstance(value, str) and len(value) <= MAX_NAME_CHARS and bool(_NAME.match(value))


def _is_namespace(value):
    return isinstance(value, str) and len(value) <= MAX_NAME_CHARS and bool(_NAMESPACE.match(value))


def _is_reference(value):
    """Say whether a value is an entity reference: [<kind>:][<namespace>/]<name>."""
    if not isinstance(value, str):
        return False
    kind, colon, rest = value.partition(":")
    if not colon:
        rest = value
    elif not _KIND.match(kind):
        return False
    namespace, slash, name = rest.partition("/")
    if not slash:
        name = rest
    elif not _is_namespace(namespace):
        return False
    return _is_name(name)


def _entities(text):
    """Return the entities a catalog file describes. Raises CatalogError("not_understood")."""
    if not isinstance(text, str) or len(text) > MAX_CHARS:
        raise CatalogError("not_understood")
    documents = None
    try:
        documents = []
        for document in yaml.safe_load_all(text):
            documents.append(document)
            if len(documents) > MAX_ENTITIES:
                break
    except Exception:
        documents = None  # The parser's message can quote the file: none of it is kept.
    if documents is None:
        raise CatalogError("not_understood")
    entities = [d for d in documents[:MAX_ENTITIES]
                if isinstance(d, dict) and isinstance(d.get("apiVersion"), str)
                and isinstance(d.get("kind"), str)]
    if not entities:
        raise CatalogError("not_understood")
    return entities


def component(text, repository):
    """Return the component a repository's catalog file describes.

    Raises CatalogError with `not_understood`, `no_component` or `not_allowed`.
    """
    found = []
    for entity in _entities(text):
        if entity["kind"] == "Component":
            metadata = entity.get("metadata")
            found.append((metadata if isinstance(metadata, dict) else {},
                          entity.get("spec") if isinstance(entity.get("spec"), dict) else {}))
    if len(found) > 1:
        named = [(m, s) for m, s in found
                 if isinstance(m.get("name"), str) and m["name"].lower() == str(repository).lower()]
        found = named if len(named) == 1 else []
    if len(found) != 1:
        raise CatalogError("no_component")

    metadata, spec = found[0]
    name = metadata.get("name")
    namespace = metadata.get("namespace", DEFAULT_NAMESPACE)
    owner = spec.get("owner")
    system = spec.get("system")
    if (not _is_name(name) or not _is_namespace(namespace) or not _is_reference(owner)
            or (system is not None and not _is_reference(system))
            or len(name) + len(ENTRY_SUFFIX) > MAX_NAME_CHARS):
        raise CatalogError("not_allowed")
    return Component(name=name, namespace=namespace, owner=owner, system=system or "")


# --- laying out an entry ------------------------------------------------------


def _quoted(value):
    """Return a value as a double-quoted string that is valid whatever it holds."""
    return json.dumps(str(value), ensure_ascii=False)


def _within(reference, namespace):
    """Return a reference that names the same thing from an entity in `namespace`."""
    if namespace == DEFAULT_NAMESPACE:
        return reference
    kind, colon, rest = reference.partition(":")
    if not colon:
        kind, rest = "", reference
    if "/" in rest:
        return reference
    return f"{kind}:{namespace}/{rest}" if kind else f"{namespace}/{rest}"


def entry(component, organisation, repository, branch, folder, filename, title, description, published):
    """Return the catalog entry for a document, as the text of its file.

    The layout is fixed by specs/010-backstage-catalog-entry/contracts/catalog-entry.md.
    """
    name = component.name + ENTRY_SUFFIX
    if len(name) > MAX_NAME_CHARS:
        raise CatalogError("not_allowed")
    slug = f"{organisation}/{repository}"
    lines = [
        "apiVersion: backstage.io/v1alpha1",
        f"kind: {ENTRY_KIND}",
        "metadata:",
        f"  name: {_quoted(name)}",
    ]
    if component.namespace != DEFAULT_NAMESPACE:
        lines.append(f"  namespace: {_quoted(component.namespace)}")
    lines += [
        f"  title: {_quoted(title)}",
        f"  description: {_quoted(description)}",
        "  annotations:",
        f"    github.com/project-slug: {_quoted(slug)}",
        "    backstage.io/source-location: "
        + _quoted(f"url:https://github.com/{slug}/tree/{branch}/{folder}/"),
        '    backstage.io/techdocs-ref: "dir:."',
        f"    {PUBLISHED}: {_quoted(published)}",
        "  tags:",
        "    - threat-model",
        "    - stride",
        "  links:",
        "    - url: " + _quoted(f"https://github.com/{slug}/blob/{branch}/{folder}/{filename}"),
        '      title: "Threat model"',
        "      icon: docs",
        "spec:",
        f"  type: {ENTRY_TYPE}",
        f"  owner: {_quoted(_within(component.owner, component.namespace))}",
    ]
    if component.system:
        lines.append(f"  system: {_quoted(_within(component.system, component.namespace))}")
    lines += [
        "  dependsOn:",
        "    - " + _quoted(f"component:{component.namespace}/{component.name}"),
    ]
    return "\n".join(lines) + "\n"


# --- an entry that is already there -------------------------------------------


def _only_entry(text):
    """Return the one entity of a file when it is an entry of this kind, else None."""
    try:
        entities = _entities(text)
    except CatalogError:
        return None
    if len(entities) != 1:
        return None
    entity = entities[0]
    spec = entity.get("spec")
    if entity["kind"] != ENTRY_KIND or not isinstance(spec, dict) or spec.get("type") != ENTRY_TYPE:
        return None
    return entity


def is_entry(text):
    """Say whether a file is a catalog entry of this kind: exactly one Resource of this type."""
    return _only_entry(text) is not None


def published(text):
    """Return the date last published that an entry gives, or "" when it gives none."""
    entity = _only_entry(text)
    metadata = entity.get("metadata") if entity else None
    annotations = metadata.get("annotations") if isinstance(metadata, dict) else None
    value = annotations.get(PUBLISHED) if isinstance(annotations, dict) else None
    return value if isinstance(value, str) and _DATE.match(value) else ""


def same_entry(one, other):
    """Say whether two entries are the same, leaving out the date last published."""
    return _PUBLISHED_LINE.sub("", one or "") == _PUBLISHED_LINE.sub("", other or "")
