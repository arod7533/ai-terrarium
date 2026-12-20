# ZimaOS image updates

Normal manual updating still works: use the digest in the successful GitHub Actions summary and preserve the existing app ports, mounts, user and secrets. Never resume an incompatible historical profile after changing source.

## Optional automatic updates

CI promotes `ghcr.io/arod7533/ai-terrarium:stable` only after tests, offline actual-container checks, image publication, and artifact upload pass. A host-side timer can check every 15 minutes, resolve that channel to a digest, and update only the existing Terrarium Compose image line. The installed Compose file stays digest-pinned. Nothing starts inference automatically.

The updater discovers the current Compose path and project from container labels; it refuses multiple config files, multiple services, unexpected mounts, missing identity or unknown source revision. It preserves ports, mounts, tokens and other settings. If ZimaOS uses an unsupported Compose layout, it refuses rather than creating a competing app.

Automatic updates require host Python 3, Docker Compose v2, systemd, curl, and root access. No installer has been run on the actual ZimaOS host yet. Admin SSH authentication was unavailable; the restricted inspection key is unchanged.

### One-time setup, if wanted

First let any experiment finish or explicitly pause it. Do not start runs or observers during the first setup: older images lack the shared maintenance lock. Substitute the published 40-character source commit below; the script and installed files are downloaded from that exact commit.

```sh
curl --fail --silent --show-error \
  https://raw.githubusercontent.com/arod7533/ai-terrarium/SOURCE_COMMIT/deploy/zimaos/install-updater.sh \
  -o /tmp/install-terrarium-updater.sh
sudo sh /tmp/install-terrarium-updater.sh SOURCE_COMMIT
```

This performs one bootstrap update, then enables the timer. Subsequent updates use a cross-process lock to block new app run/resume, routing revalidation, observer and delivery-batch entry points during deployment. Active jobs and unresolved ledger attempts cause updates to skip. Direct external scripts that do not participate in this lock must not run concurrently with the updater.

The updater saves the original Compose file, actual old image identity, and consistent SQLite backups under `/DATA/AppData/terrarium/update-backups/`. Backups are retained, not automatically pruned. It recreates only the named service and waits for the exact new image to become healthy. Failure restores the prior image and checks health again. It does not restore databases automatically; future schema-changing releases require a separately reviewed migration/rollback plan.

```sh
sudo systemctl start terrarium-update.service
sudo journalctl -u terrarium-update.service -n 30 --no-pager
sudo systemctl disable --now terrarium-update.timer
```

Disable the timer before intentionally pinning an older image, or it will later move the app back to the stable channel. Keep downloaded backups and the old image until the new app is verified. Recheck timer installation after ZimaOS OS upgrades, which may replace host system files.

## Validation boundary

Local tests cover image-line preservation, idle/unresolved-work checks with real SQLite, backup and image rollback behavior with mocked Docker, and app maintenance exclusion. CI checks the actual container. Actual ZimaOS project-label discovery, host prerequisites and update/rollback remain unverified until installation.

Design references: [Compose project identity](https://docs.docker.com/compose/how-tos/project-name/), [systemd timers](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html).
