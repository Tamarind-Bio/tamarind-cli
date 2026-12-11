# Custom Tools CLI

The Custom Tools CLI, available in `tamarind-cli` 0.4.0 and later, takes a local
tool folder through validation, build, monitoring, and publication. It is useful
for a person working in a terminal, a CI job, or an agent with filesystem access.

## Install and authenticate

Install or upgrade the CLI and confirm the installed version:

```bash
uv tool install --upgrade tamarind-cli
tamarind --version
```

Authenticate with an API key from the Tamarind web app (Settings → API):

```bash
export TAMARIND_API_KEY="sk_..."  # recommended for agents and CI

# Or store the key in ~/.tamarind/config.json:
tamarind auth login
```

The examples below use `--json` so their output is stable for scripts and
agents. Global options such as `--json`, `--profile`, and `--api-base` must
appear before `custom-tools`.

## End-to-end workflow

Suppose the source is in `./my-tool` and has this typical shape:

```text
my-tool/
├── Dockerfile
├── run.sh
├── config.json
└── ...
```

`Dockerfile` and `config.json` are required. `run.sh` is strongly recommended because the runtime
invokes it directly. `config.json` must be a JSON object; the server validates its full semantics.

Run the lifecycle in this order. First, validate locally. This step does not
authenticate, upload, or build anything:

```bash
tamarind --json custom-tools validate ./my-tool
```

Next, resolve the durable Tool identity with an exact lookup:

```bash
tamarind --json custom-tools get my-tool
```

Branch on that command's exit code before continuing:

| Exit | Meaning | Next step |
|---|---|---|
| `0` | The Tool exists and is visible | Reuse it; do not run `create` |
| `4` | The Tool was not found or is not visible | Confirm the name is unclaimed, then run `create` |
| any other nonzero value | Authentication, transport, or another failure | Stop and handle the error |

For a confirmed unclaimed name, create the identity once:

```bash
tamarind --json custom-tools create my-tool --display-name "My Tool"
```

Package, upload, and build a Version, then wait for monitoring to finish:

```bash
tamarind --json custom-tools build my-tool ./my-tool \
  --idempotency-key release-1 \
  --wait --timeout 1800 --poll-interval 10
```

Finally, publish the completed Version using the `version.version` returned by
the build:

```bash
tamarind --json custom-tools publish my-tool VERSION
```

A successful local validation returns:

```json
{"valid": true, "errors": [], "warnings": []}
```

A build result has this general shape:

```json
{
  "action": "build",
  "version": {
    "version": "v3",
    "toolName": "my-tool",
    "status": "Complete",
    "terminal": true
  }
}
```

Use `version.version`, such as `v3`, for Version operations. The SDK retains opaque
ETags internally so existing resource handles cannot cross tool deletion and name reuse.

Use exact reads for identity checks: `custom-tools get NAME` for a Tool and
`custom-tools version NAME VERSION` for a Version. The `list`, `versions`,
and `logs` commands each return one page; follow `nextCursor` with `--cursor`
until it is `null` when a complete collection or log stream is required.

Use an idempotency key for builds initiated by automation. If delivery of the
first response is ambiguous, retrying with the same key returns the already
admitted Version instead of starting a duplicate build. In the SDK, retain the
same Tool snapshot and key for retries. Both `custom_tools.get()` and items from
`custom_tools.list()` carry the ETag needed for conditional operations and keyed
builds. The CLI selects its Tool with `get()` automatically.

## Runtime contract

The built tool runs with the following contract:

- The working directory is `/app`.
- Scalar inputs are supplied through environment variables.
- File inputs are mounted read-only under `/app/inputs/`.
- Write durable result files under `/app/out/`.
- Runtime network access is unavailable unless `config.json` lists the host under
  `network.allowedHosts` (HTTPS only); include required weights and assets in the
  image or inputs.
- Network access is available while the image is built.

## Secret variables

A tool that needs a key lists its name in `config.json` `secretEnvVars` (names
only) and the value is saved separately, write-only. A build is refused while a
listed name has no saved value. A change reaches runs at the next build;
versions already built keep the values they were built with.

```bash
# from stdin (never as an argument, so it stays out of shell history)
printf %s "$OPENAI_API_KEY" | tamarind custom-tools secret set my-tool OPENAI_API_KEY
# or from a file, or several NAME=value lines in one write
tamarind custom-tools secret set my-tool OPENAI_API_KEY --file key.txt
tamarind custom-tools secret set my-tool --env-file .env.secrets
tamarind custom-tools secret list my-tool          # names only
tamarind custom-tools secret clear my-tool OPENAI_API_KEY --yes
tamarind custom-tools validate ./my-tool --tool my-tool   # warns on names with no value
```

From Python: `tool.set_secret_env({"OPENAI_API_KEY": value})`,
`tool.secret_env_names()` and `tool.clear_secret_env("OPENAI_API_KEY")`. Values
are never returned. Only an editor of the tool can use these.

The local validator catches archive hazards, a missing `Dockerfile`, and basic
`config.json` syntax/shape problems before upload. The server remains
authoritative for the full configuration contract and build outcome.

## Monitor and reattach

For both `build --wait` and `version --wait`, `--timeout` starts when Version
monitoring begins. It does not include earlier work: local validation,
packaging, upload, and build admission for `build`, or the initial Tool and
Version reads for `version`. Use a process-level or CI deadline as well when the
entire CLI invocation must be bounded.

Exit code 7 means the monitoring timeout elapsed; the remote build may still be
running. Do not start a new build just because monitoring timed out. Reattach by
numbered Version instead:

```bash
tamarind --json custom-tools version my-tool VERSION \
  --wait --timeout 1800 --poll-interval 10
```

Read build logs, following the returned cursor when the response has another
page:

```bash
tamarind --json custom-tools logs my-tool VERSION
tamarind --json custom-tools logs my-tool VERSION --cursor NEXT_CURSOR
```

Once the CLI has a durable Version, monitoring timeout and failure errors retain
`toolName` and `version` in their structured detail. Errors
from the initial `build --wait` monitoring phase also include `action`; errors
from a later `version --wait` reattachment do not. A failure before build
admission has returned a Version cannot provide this handle, which is why
automated builds should reuse their idempotency key after an ambiguous request.

## Publish and roll back

Publishing changes which completed Version is active. List Versions, inspect the
candidate, and publish its version number:

```bash
tamarind --json custom-tools versions my-tool
tamarind --json custom-tools version my-tool VERSION
tamarind --json custom-tools publish my-tool VERSION
```

Rollback uses the same operation: publish the number of an older known-good,
completed Version.

## Update, cancel, and delete

Inspect and update the tool metadata:

```bash
tamarind --json custom-tools get my-tool
tamarind --json custom-tools update my-tool --display-name "My Renamed Tool"
```

Cancellation and deletion are destructive. Non-interactive callers must pass
`--yes` explicitly:

```bash
tamarind --json custom-tools cancel my-tool VERSION --yes
tamarind --json custom-tools delete my-tool --yes
```

If a mutation returns `412 Precondition Failed`, refetch the Tool or Version,
confirm the mutation is still appropriate, and retry with the refreshed state.

## Command reference

| Command | Purpose | Useful options |
|---|---|---|
| `custom-tools list` | Read one page of visible tools | `--limit`, `--cursor` |
| `custom-tools get NAME` | Read one tool | — |
| `custom-tools create NAME` | Create a tool identity | `--display-name` |
| `custom-tools update NAME` | Change tool metadata | metadata options |
| `custom-tools validate FOLDER` | Validate local source without auth or upload | `--tool` (also checks saved secret values) |
| `custom-tools build NAME FOLDER` | Package, upload, build, and optionally monitor a Version | `--idempotency-key`, `--wait`, monitoring `--timeout`, `--poll-interval` |
| `custom-tools versions NAME` | Read one page of a tool's Versions | `--limit`, `--cursor` |
| `custom-tools version NAME VERSION` | Read or monitor one exact Version | `--wait`, monitoring `--timeout`, `--poll-interval` |
| `custom-tools logs NAME VERSION` | Read one page of build logs | `--cursor` |
| `custom-tools cancel NAME VERSION` | Cancel an active build | `--yes` |
| `custom-tools publish NAME VERSION` | Make a completed Version active | — |
| `custom-tools delete NAME` | Delete a tool | `--yes` |
| `custom-tools secret set NAME VARIABLE` | Save a secret value (stdin or `--file`) | `--file`, `--env-file` |
| `custom-tools secret list NAME` | Names of the secret variables with a value | — |
| `custom-tools secret clear NAME VARIABLE` | Clear a secret value | `--yes` |

Run `tamarind custom-tools COMMAND --help` for every option and default.

## CLI and MCP

The CLI and MCP are peer adapters over the public Tamarind API:

```text
                         ┌─ Python SDK ─ CLI
Public Custom Tools API ─┤
                         └─ async HTTP adapter ─ MCP
```

The MCP server does not shell out to the CLI. Both surfaces use the same public
contract, but they fit different execution environments:

- Use the CLI for local folders, shell scripts, CI, and agents with filesystem
  and process access.
- Use MCP for remotely authenticated agents. Its equivalent lifecycle tools are
  `deployCustomTool` and `getCustomTool`.

GitHub connection and push-to-deploy authorization are not part of the 0.4.0
release. The supported CLI path starts from a local source folder.

SDK Tool objects are snapshots. Assign `tool = tool.update(...)` after an update, and
`tool = tool.refresh()` after a build before starting a different build. For builds without an
idempotency key, upload creation checks the snapshot before transferring bytes; build admission
checks it again. Keyed builds using the retained Tool snapshot defer the revision check
to replay-aware admission so a retry can recover a previously committed result. For a different
build after the tool changes, review its latest state before retrying.

`version.cancel()` requests cancellation of that exact active build even if its status advanced.
Use `version.cancel(if_unchanged=True)` when cancellation should require the observed state.
Cancellation is asynchronous; continue monitoring until the version is terminal.

## Run a version as a test

The `test` command submits a real job using an exact completed build. It does not
publish the version, and the job appears in the website tool's Test history.
This uses compute, just like an ordinary submission.

```bash
tamarind custom-tools versions my-tool
tamarind --json custom-tools test my-tool --version v3 \
  --input inputs.yaml --set numDesigns=10 --name my-tool-smoke
tamarind status my-tool-smoke
tamarind wait my-tool-smoke --timeout 600
```

`--input` accepts a settings mapping or the existing `{type, jobName, settings}`
envelope. `--set` overrides individual settings, and `--name` overrides the job
name from the file. Omit the name for an automatically generated unique name.
Settings can also come from stdin with `--input -`.

The command returns a receipt with `jobName`, `id`, `type`, `status`, and
`createdAt`; it does not wait for execution. For design-batched tools, this is the
logical parent job. Use existing `status`, `wait`, and `results` commands to follow
it. A submission timeout or server failure may mean the job was accepted; error
details preserve the job name so you can check it before retrying.

Python callers use the same implementation:

```python
from tamarind import Tamarind

with Tamarind() as client:
    tool = client.custom_tools.get("my-tool")
    job = tool.test({"numDesigns": 10}, version="v3")
    print(job.job_name, job.status)
```

`tool.test()` requires a numbered version such as `v3` and returns a `CustomToolTestJob`
receipt. It resolves the selected version, checks the tool's identity internally to reject
stale handles, and explicitly marks the run as a test. Version pins alone never
turn normal submissions into tests.
