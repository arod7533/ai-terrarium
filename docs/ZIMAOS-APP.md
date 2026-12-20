> Current access: new app builds open directly in local mode, without a token prompt. Paid authorization and budgets remain enforced. State-changing browser requests must have a matching Origin. This is local-network access, not Zima single sign-on; do not expose the port publicly. Set `TERRARIUM_AUTH_MODE=token` to restore the previous token gate. Historical token instructions below describe earlier builds.

# Install Terrarium as one ZimaOS app

The normal deployment is one container with a private browser control page, not a terminal session. The ZimaOS tile manages its status/start/stop/logs; the page manages readiness, bounded runs, pause/resume and event inspection. Starting or restarting the container never dispatches inference or resumes an interrupted run.

## What stays on ZimaOS

| Location | Purpose |
|---|---|
| `/DATA/AppData/terrarium/terrarium.sqlite` and SQLite WAL files | World history, billing evidence and app run status |
| `/DATA/AppData/terrarium/control_token` | Separate access token for the private control page |
| `/DATA/AppData/terrarium/app.lock` | Prevent multiple app workers from sharing the data directory |
| `/DATA/.config/terrarium/secrets/openrouter_api_key` | Existing provider secret, mounted read-only |
| Installed Docker image and ZimaOS app configuration | Runtime and dashboard tile |

The Mac keeps the development checkout. Git, Python/uv installs and a source checkout are not needed on ZimaOS once the published app is installed. The temporary Docker configuration directory can remain empty; it is not part of the app.

## Build and import

The repository's **Test and publish ZimaOS app** Actions workflow runs the Python suite, builds a Linux amd64 image, executes an offline secret/storage check with a fake key, and verifies that the actual container serves its page and health endpoint. Only then does it publish a commit-tagged GHCR image and a `zimaos-app` artifact containing `docker-compose.zimaos.yaml`, pinned to its image digest. CI never receives the real provider key or calls a live model.

1. After the first successful build, ensure the GitHub container package `ai-terrarium` is public so ZimaOS can pull without registry credentials. The repository is already public, but GHCR defaults new packages to private. If necessary, open the package settings in GitHub and change package visibility to public. The image contains code and locked dependencies, not secrets or run data.
2. Prepare the persistent directory once, using ZimaOS file-management permissions or this command in its terminal:

   ```sh
   sudo install -d -o 999 -g 1000 -m 700 /DATA/AppData/terrarium
   ```

   UID 999 / GID 1000 match the account already checked on this machine. The existing key file must also be readable by that account. Do not loosen it to world-readable.
3. Download the successful build's **zimaos-app** artifact from GitHub Actions and unzip it on the Mac.
4. In ZimaOS, choose **Install a customized app → Import**, then import/paste `docker-compose.zimaos.yaml`. Check the two host paths, user `999:1000` and port `8787` before installing. Do not import the unrendered source template.
5. Start **Terrarium** and open its tile. The page is served at `http://<zima-address>:8787/` on your private network. There is no public ingress configuration.
6. Open the app's ZimaOS logs. Copy the **control-page access token** into the Terrarium page. This is not the OpenRouter key. Do not paste either token into chat. The control token persists across restarts in the data directory.
7. Click **Check secret and storage**, then start an **Offline fixture** run. Inspect its six decisions and synthetic cost. Restart the app from ZimaOS; the history should remain and no run should start automatically.

The import uses absolute paths and a read-only bind for the key file rather than relying on host shell variables or a local build context. ZimaOS import behavior still needs confirmation on the target machine; inspect the imported settings if its UI drops an advanced Compose option.

## Paid runs in this same app

Select OpenRouter, supply an exact model and endpoint tag, set price ceilings and a run allowance, and explicitly authorize the run. The app uses the existing adapter and ledger: catalog preflight, reserved cost, no fallback/retries, persisted received evidence and validated atomic world effects.

Current operator limits are at most 18 decisions per run, 256 output tokens per request, $2 per-run allowance and $20 per UTC month across hosted runs. Fake accounting is separate. The session checks a 120-second allowance before each decision, with a 30-second SDK network timeout; these are not a hard absolute cancellation deadline for an in-flight request. Pause finishes the current decision safely before stopping. Resume requires an explicit click, preserves the original total run allowance and cannot move an old run into a new accounting month.

Price-derived reservations use full endpoint context capacity. Unknown dispatch/billing or failed routing checks stop execution rather than guessing or silently switching providers. The run inspector displays saved attempt/routing evidence, including responses that never committed a world decision. For a settled routing-only pause, **Recheck saved routing** verifies the existing response locally after a catalog preflight GET. It sends no model request, preserves the original charge/receipt/proposal and does not resume the run. It can explicitly upgrade the original v2 identity policy to v3 only when the model, route, prices, budget references and operational limits remain unchanged. Unknown dispatch, missing billing and overruns are not cleared by this action. There is no general refund/skip/reconciliation UI yet.

Keep provider account/key caps as backstops. A catalog's declared support does not establish real endpoint reliability, billing semantics or privacy compliance. Canonical model IDs and provider-native IDs are recorded separately: an exact reviewed alias may identify the expected model without establishing unchanged weights or exact endpoint response identity, which remains explicitly unverified.

The app token protects controls and history. It is sent only in a request header, stored for the current browser session and absent from static HTML. This is a private-network HTTP app; do not port-forward it. No public publishing or remote execution endpoint is introduced.

## Cleanup after successful app verification

Do not delete the temporary clone until the app is installed, its offline run survives a restart, and any existing run data is accounted for. Keep the data directory, its control token and the provider secret.

Before removal, inspect the clone and prior containers in the ZimaOS terminal:

```sh
git -C /DATA/projects/ai-terrarium status --short
find /DATA/projects/ai-terrarium/data -maxdepth 2 -type f 2>/dev/null
docker ps -a --filter ancestor=terrarium-private:local
```

If the temporary clone's `data/` contains a database, preserve it and choose which history to migrate before running the new app; do not overwrite a newer database or copy an active SQLite file without a consistent backup. Once inspected, remove only the verified temporary clone and named test containers/images. Do not run broad Docker pruning, remove unrelated ZimaOS apps or delete volumes. No host cleanup has been performed by this repository workflow.


## Model selection defaults

The next UI image provides curated model/endpoint dropdowns with Mistral Small 3.2 and DeepInfra FP8 selected. Native tools and 256 output tokens are the form defaults; price ceilings remain $1/$5 per million input/output tokens. Add further routes only as explicitly reviewed choices. These defaults are convenience settings, not proof of current endpoint availability or prices; preflight still checks each new hosted run. They do not change saved runs, world/condition choices, the offline-provider default or the unchecked paid authorization.


## Compact history and inspection

The next image shows eight history entries per page with search (run ID, condition or status). Select one run to see compact progress/cost/error cards, then filter decisions by agent or outcome. Decision pages contain at most fifteen rows. Select a turn number to inspect its result; expand context/output/full record only when needed. Raw summaries and routing remain accessible in collapsed sections. The new-run form is collapsed by default and paid authorization clears after submission. Paging changes presentation only; stored records are retained.
