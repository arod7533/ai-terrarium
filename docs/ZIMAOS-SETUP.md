# Private ZimaOS readiness check

For normal installation and operation through the ZimaOS UI, use the [Terrarium app guide](ZIMAOS-APP.md). The commands below are optional development diagnostics, not the intended everyday interface.

This is an offline setup check, not a live simulation runner. It checks that the container can read the secret file and commit a temporary SQLite database on the intended filesystem. It never contacts OpenRouter, confirms key validity or spends credits. The Compose service has no network and exposes no ports. Image building still downloads public base images and locked dependencies.

## Prerequisites

On ZimaOS, check:

```sh
docker --version
docker compose version
```

The repository must contain the readiness configuration described here; a clone made before this change needs to be updated after the change is pushed. The private key stays outside the repository at `$HOME/.config/terrarium/secrets/openrouter_api_key`.

## Configure without putting a key in commands

Run from the ZimaOS clone, as the same user who owns the secret:

```sh
cd "$HOME/projects/ai-terrarium"
mkdir -p data
chmod 700 data
export TERRARIUM_UID="$(id -u)"
export TERRARIUM_GID="$(id -g)"
export TERRARIUM_SECRET_FILE="$HOME/.config/terrarium/secrets/openrouter_api_key"
docker compose build readiness
docker compose run --rm readiness
```

These variables contain only IDs and a path, not the key. If Docker requires `sudo`, retain these three nonsecret variables explicitly rather than allowing `sudo` to substitute root's home or identity:

```sh
sudo env TERRARIUM_UID="$TERRARIUM_UID" TERRARIUM_GID="$TERRARIUM_GID" TERRARIUM_SECRET_FILE="$TERRARIUM_SECRET_FILE" docker compose build readiness
sudo env TERRARIUM_UID="$TERRARIUM_UID" TERRARIUM_GID="$TERRARIUM_GID" TERRARIUM_SECRET_FILE="$TERRARIUM_SECRET_FILE" docker compose run --rm readiness
```

The service runs as your host UID/GID so the owner-only secret remains readable without broadening permissions. Compose mounts it at `/run/secrets/openrouter_api_key` using the [file-based secret mechanism](https://docs.docker.com/compose/how-tos/use-secrets/). The host `data/` directory is mounted at `/data`. Source code and the container root filesystem are read-only at runtime, and the Docker build context excludes local data and environment files.

Expected output:

```json
{"check":"offline_ready","secret_file_readable":true,"storage_writable":true,"network_requests":0,"key_validated_with_provider":false}
```

The temporary probe is removed; no simulation run is created. A successful check establishes only local readiness. Image tags are version labels, not immutable digests; pin deployed artifacts before unattended operation. Live runner configuration, complete operational limits and an explicitly bounded paid smoke remain separate work.
