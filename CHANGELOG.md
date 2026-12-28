# Changelog

## Unreleased

### Added
- `tm.latest_checkpoint()` and `tm.resume_dir()`: on a retried attempt (the platform retries a run whose
  machine was lost and restores the last complete checkpoint the earlier attempt uploaded), the restored
  checkpoint to load and the directory it was restored into (`TAMARIND_RESUME_DIR`). Both return `None`
  on a fresh run and never raise.
- `tamarind custom-tools secret set|list|clear`: save a tool's secret variables (`secretEnvVars`)
  without the website. A value is read from stdin or `--file`, never a command-line argument, and
  `--env-file` sets several in one write; only names are ever shown. From Python:
  `tool.set_secret_env`, `tool.secret_env_names`, `tool.clear_secret_env`.
  `custom-tools validate --tool NAME` warns about listed names with no saved value, and no longer
  warns about network calls when `config.json` lists `network.allowedHosts`.
- Custom tools can run on `H100` (`gpu_type="H100"`, config.json `gpuType: H100`,
  `@tm.training_run(gpu="H100")`), including 4 per training run with `gpu_count=4`. The generated
  Custom Tools and v1 clients are resynced from the website: they accept and return H100, and also
  carry the fields added since the last sync (`gpuCount`, `diskGi`, `trainable`, `servesModels`,
  config validation, and `client.jobs.continue_` for `POST /jobs/{jobId}/continue`).
- `tm.base_model("facebook/esm2_t33_650M_UR50D")`: a training run records which pretrained model it
  finetuned from, in `model.jsonl`. It names the starting weights on the trained model's page and in
  the models table's "Base model" column, which a custom tool's model had no way to fill. A later
  call replaces the earlier one; a value that is not a string, such as a hyperparameter that was
  never set, is reported on stderr and not recorded.
- `tm.log_dataset(rows, role="validation", name=, key=)`: a training run records which rows it
  trained, validated or tested on, as an order-independent fingerprint, a row count and a name
  in `datasets.jsonl`. The rows are never written. The platform ranks an experiment's runs
  together only when they report the same validation set.
- `@tm.splitter` now records the train, validation and (optional) test sets it returns, the
  same way, and returns its result unchanged.
- `@tm.training_run(gpu=, gpu_count=4)`: a training run on several GPUs of the tool's one type
  (1 or 4, on `L40S` and `A100`). The script starts one process per GPU itself (torchrun), and
  `tm.log`, `tm.checkpoint`, `tm.log_dataset`, `tm.base_model` and `@tm.splitter` then write from rank 0 only
  (`RANK`, else `LOCAL_RANK`), so a metric or a checkpoint is recorded once and not once per
  GPU. In another process `tm.checkpoint()` returns a scratch directory that is not part of the
  run. A run of one process is unchanged.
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

### Changed
- A response that doesn't match the generated contract now says why it most likely happened: when
  the server names its oldest supported client (`X-Tamarind-Min-Cli-Version`), "This server needs
  tamarind-cli >= X (you have Y); upgrade with `pip install -U tamarind-cli`", and otherwise that an
  outdated CLI is the usual cause, with the installed version. Any other error from a server that
  named a newer minimum carries the same sentence.
- `@tm.training_run(training_timeout_hours=12)` is the new name for `timeout_hours=`, and the
  `finetune` block it describes carries `trainingTimeoutHours` instead of `timeoutHours`. It caps
  training runs only; a prediction job serving the trained model is capped by config.json
  `maxRuntimeSeconds`, like any other job. `timeout_hours=` is still accepted; giving both is fine
  when they agree and raises `FinetuneSpecError` when they differ. Needs the platform build that
  reads `training_timeout_hours=` / `trainingTimeoutHours`.
- v1 calls weighted hours "compute hours" now (tamarind-website#8549). The fields are renamed in
  the v1 API, the SDK and `tamarind` v1 commands: `weightedHours` is `computeHours` (jobs, batches,
  estimates, pipeline estimates, benchmark estimates), `weightedHoursBudget` is
  `computeHoursBudget` (job and batch submits), `perJobWeightedHours` is `perJobComputeHours`
  (`/me`), `dollarsPerWeightedHour` is `dollarsPerComputeHour` (organization contract),
  `maxWeightedHours` / `spentWeightedHours` are `maxComputeHours` / `spentComputeHours`
  (benchmarks), and the usage metric and budget unit `weightedHours` are `computeHours`. Commands
  that print classic's job row (`status`, `jobs`) keep its `WeightedHours` column, now read from
  v1's `computeHours`; classic mode is unchanged.
- With v1 on for the key, `tamarind jobs --help` and `tamarind tools --help` list the v1 commands
  under them (`jobs get`, `jobs estimate`, `jobs search`, `jobs rerun`, `tools recommend`...), then
  today's command and its options ("With no subcommand"). They ran before but were not listed.
  Classic help is unchanged. `tamarind logs --help` no longer says which service answers.

### Fixed
- A key the API refuses (unknown, revoked or expired) is a sign-in error everywhere: `AuthError`,
  exit 3, with the API's message. It used to depend on the command: `tamarind projects list` and
  the other v1 commands said v1 "isn't enabled for this account yet" (exit 2), and `jobs`,
  `status` and `auth status` failed with "Access denied: Forbidden" (exit 1). `auth status` now
  reports `verified: false` for such a key, and `auth login` refuses to save it. A working key
  with v1 off is unchanged.
- One failed v1 check (`GET /me` timing out, a 5xx or a 429) no longer reads as "v1 is off" for
  five minutes. It is no longer cached, so the next command asks again, and an operation only v1
  has asks again and, if there is still no answer, says the v1 API didn't answer
  (`V1UnreachableError`, exit 1) instead of that v1 isn't enabled for the account.
- `tamarind validate`, `client.jobs.validate` and `client.jobs.validate_batch` keep the v1 API's
  warnings. They were dropped, so settings v1 flagged ("Boltz stops on it") came back as a bare
  `valid: true`. The verdict (and each batch row) has a `warnings` list when v1 sends one, with
  v1's entries; `tamarind validate` prints a `warning:` line for each. Today's keys are unchanged,
  and with no warning, or on the classic API, there is no `warnings` key.
- v1 calls (SDK and CLI) send only the query parameters you set. They used to send the
  documented defaults too, so `client.molecules.list()` and `tamarind molecules list` were
  refused ("`sequenceMatch` only applies with `mode=sequence`"), a sequence search was refused
  for its `dir`, and a list by `node_run_id` was held to your own groups instead of your
  organization's. Defaults are unchanged: the server applies them.
- An error from an operation only v1 has (`client.projects.get`, `client.jobs.get`,
  `tamarind projects get`...) is the classic class for its status too, as errors from today's
  methods already were: a 404 is a `NotFoundError`, a 400 or 422 a `ValidationError`, a 401 an
  `AuthError`, a 429 a `RateLimitError`, budget or quota a `BudgetError`, anything else an
  `APIError` with `status_code`. It is still a `ProblemError` with v1's problem document, and
  exit codes are unchanged. In `--json` output these commands' `error.type` now reads
  `NotFoundProblem`, `ValidationProblem` and so on, where it read `ProblemError`.

### Removed
- `tamarind org sub-orgs` and `client.organization.list_sub_organizations`. The v1 API no longer
  serves `/organization/sub-organizations` (removed in tamarind-website#7925), so both already
  answered 404.
