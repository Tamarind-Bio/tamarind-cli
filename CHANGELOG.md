# Changelog

## Unreleased

### Added
- `tm.log_dataset(rows, role="validation", name=, key=)`: a training run records which rows it
  trained, validated or tested on, as an order-independent fingerprint, a row count and a name
  in `datasets.jsonl`. The rows are never written. The platform ranks an experiment's runs
  together only when they report the same validation set.
- `@tm.splitter` now records the train, validation and (optional) test sets it returns, the
  same way, and returns its result unchanged.
- Benchmarks, with v1 on for the key: `client.benchmarks.list`, `get`, `validate`, `create`,
  `update`, `estimate`, `run`, `stop_run`, `results`, `delete` and `leaderboards`, and
  `tamarind benchmarks …`.
  `results(format_="csv")` (`--format csv`) returns the CSV. One too big to send inline is
  fetched from its signed link, with no credentials sent there.
- Agent builder, with v1 on for the key: `client.agent_builder.*` and `tamarind agent-builder …`
  (agents, skills, the catalog and your Tamarind agent's settings). `validate_agent` and
  `validate_skill` check a save with nothing saved, and `list_agent_versions` and
  `list_skill_versions` list the versions (`agents|skills validate` and `versions ID`).
- `client.molecules.update_properties` and `tamarind molecules update-properties`.
- `--output/-o FILE` on v1 commands that can answer with something other than JSON.
- Service-account sign-in with OAuth client credentials (`--client-id`,
  `TAMARIND_CLIENT_ID` and `TAMARIND_CLIENT_SECRET`, `Tamarind(client_id=, client_secret=)`).
  The token comes from the API's `https://api.tamarind.bio/oauth/token` (api-staging's for
  staging); a browser sign-in stays on the website's address.

### Removed
- `tamarind org sub-orgs` and `client.organization.list_sub_organizations`. The v1 API no longer
  serves `/organization/sub-organizations` (removed in tamarind-website#7925), so both already
  answered 404.
