# Project handbook

This handbook describes the agent generated for **engineering-agents**. Keep it
current as the agent, its infrastructure and its workflows change.

- [Features](01-features.md): what the generated project contains.
- [Creating a component](02-creating-a-component.md): the Backstage form and what it produces.
- [Configuration](03-configuration.md): deployment parameters, tags, secrets and prerequisites.
- [Architecture](04-architecture.md): AWS resources, the request flow and the invoke interface.
- [CI/CD pipeline](05-ci-cd.md): tests, image build, deployment and branch stacks.
- [Observability](06-observability.md): logs, traces and metrics.
- [Common tasks](07-common-tasks.md): change the prompt, the model, tools and permissions.
- [The STRIDEr Slack app](08-slack-app.md): create, change and repair the Slack app.
- [STRIDEr Slack messaging](09-slack-messaging.md): how a Slack message reaches the agent and
  the reply gets back, first-time setup, and finding a failure.
- [Threat modelling sessions](10-threat-model-sessions.md): how STRIDEr leads a session, the
  persona and the skill, what the code enforces, and how to check a change.
- [Publishing to GitHub](11-publishing-to-github.md): STRIDEr's GitHub App, its key, what
  people need to know, and what to do when a publication fails.

## Reading in Backstage

The component's `catalog-info.yaml` contains `backstage.io/techdocs-ref: dir:.`. Two workflows
in this repository build the documentation and publish it to the organisation's TechDocs
store, where Backstage reads it:

- **Techdocs - Docs** (`.github/workflows/techdocs-docs.yml`) builds everything under `docs/`
  and publishes it as the documentation of this component. Open the component in the catalog
  and select **Docs**.
- **Techdocs - Specs** (`.github/workflows/techdocs-specs.yml`) builds each folder under
  `specs/` that has a `spec.md`, and publishes it as the documentation of the entity in that
  folder's `catalog-info.yaml`.

Each runs when its own files change, on any branch, and can be run by hand. They need the
repository or organisation variable `TECHDOCS_BUCKET`, and the same two account secrets the
deployment uses.

This repository intentionally has no `mkdocs.yml`: the workflow writes the MkDocs
configuration when it builds the site. Pushes that change only `docs/**` or `specs/**` run
these two workflows and not `Main` or `Branches`.

## Content review

Before treating this starter handbook as the agent's operational reference, review its
instructions, IAM permissions, deployment assumptions and limits. Template-generated
documentation does not constitute human approval.
