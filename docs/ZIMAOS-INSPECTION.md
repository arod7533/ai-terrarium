# Direct read-only ZimaOS inspection

The operator authorized a dedicated Mac SSH key at `~/.ssh/terrarium_inspect`. The ZimaOS authorized-key entry uses `restrict` plus a forced `/bin/sh /DATA/.config/terrarium/inspect` command. Invoking the shell avoids direct-execution restrictions on the data volume. Do not remove these restrictions or use this key for a shell, Docker administration, forwarding or paid run controls.

The server helper accepts only `status` and `run UUID`. It calls the existing private app's GET endpoints at localhost:8787 using the mounted control token read locally. Credentials and headers are not returned to the client. Do not publish tokens, SSH private keys or downloaded private run evidence. The public application still has no remote execution endpoint.

From this checkout:

```sh
python3 scripts/inspect_terrarium.py latest --known-hosts /tmp/terrarium-known-hosts
python3 scripts/inspect_terrarium.py status --known-hosts /tmp/terrarium-known-hosts
python3 scripts/inspect_terrarium.py 2246e796-fda3-411d-bbaa-3568daadfcd4 --known-hosts /tmp/terrarium-known-hosts --json
```

The temporary known-hosts file was populated during this session's setup. If unavailable in a later session, use an existing verified known_hosts file via `--known-hosts`, or omit the option to use SSH's normal trusted-host configuration. Host checking remains strict: verify changed/missing host identity rather than disabling checks. Authentication is noninteractive and fails instead of asking the operator to paste a password.

`latest` selects the first run returned by the app (most recent creation), not necessarily the most recent live run. Select an explicit UUID when comparing runs. The script uses only the standard library and computes diagnostics locally, so it works with the currently installed app even before server diagnostics are deployed. Inspection does not start inference, revalidate responses, change history or clear pauses. Save private JSON only to an appropriate local location when needed; it can contain complete world context and character text.

## Evidence flags

Diagnostics distinguish malformed tool JSON, nonempty wait arguments, parsed context envelopes in arguments, multiple calls, refusals and reported output at the configured token limit. Flags describe evidence, not proven causes. In particular, reaching the limit is not itself proof of truncation and does not turn a valid response into an invalid action. Historical records and charges remain unchanged.

The first direct inspection of run `2246e796-fda3-411d-bbaa-3568daadfcd4` found 15 decisions, six valid waits and nine invalid outputs; all nine contained malformed wait argument JSON echoing context and reported 256 completion tokens. The app was operator-paused, charged 1,880 ledger microdollars, and had no unresolved attempts or reserved funds. The accounting `paused=false` field refers to billing admission, not the operator's paused job status. Do not mistake that for an actively running job.
