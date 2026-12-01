# Changelog

## Unreleased

### Added
- Benchmarks, with v1 on for the key: `client.benchmarks.list`, `get`, `validate`, `create`,
  `update`, `estimate`, `run`, `stop_run`, `results`, `delete` and `leaderboards`, and
  `tamarind benchmarks …`.
  `results(format_="csv")` (`--format csv`) returns the CSV. One too big to send inline is
  fetched from its signed link, with no credentials sent there.
- Agent builder, with v1 on for the key: `client.agent_builder.*` and `tamarind agent-builder …`
  (agents, skills, the catalog and your Tamarind agent's settings).
- `client.molecules.update_properties` and `tamarind molecules update-properties`.
- `--output/-o FILE` on v1 commands that can answer with something other than JSON.
- Service-account sign-in with OAuth client credentials (`--client-id`,
  `TAMARIND_CLIENT_ID` and `TAMARIND_CLIENT_SECRET`, `Tamarind(client_id=, client_secret=)`).

### Removed
- `tamarind org sub-orgs` and `client.organization.list_sub_organizations`. The v1 API no longer
  serves `/organization/sub-organizations` (removed in tamarind-website#7925), so both already
  answered 404.
