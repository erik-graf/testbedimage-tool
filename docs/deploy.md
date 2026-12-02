# Deploy Images

`deploy` exports images **from the configured OpenStack Glance project** to an
SFTP server or an S3-compatible bucket. Use `-I` to specify comma-separated
image names; for each name, the tool selects the most recently updated
matching OpenStack image. If omitted, `-I` uses the tool's five default
AttackBed images.

Images are streamed without saving complete local copies. The destination
stores `<image-name>.img` and a `Manifest.json` recording checksums and
image metadata. The manifest is updated after each successful image transfer.

## Deploy via SFTP

```sh
uv run testbedimage deploy \
  -I atb-fw-inet-lan-dmz \
  --ssh-server images.example.org \
  --ssh-user imageuser \
  --ssh-keyfile ~/.ssh/id_ed25519 \
  --ssh-directory /srv/images
```

SFTP preserves the original layout: a new timestamped directory under
`--ssh-directory`, plus a `current` symlink pointing to that release.

```text
/srv/images/
  2026-10-14T15:30:00/
    atb-fw-inet-lan-dmz.img
    Manifest.json
  current -> 2026-10-14T15:30:00/
```

The remote parent directory must already exist.

## Deploy to S3

First configure [S3 credentials](configuration.md#s3-credentials-s3-modes-only).
Example using an OVHcloud S3-compatible bucket:

```sh
uv run testbedimage deploy \
  -I atb-fw-inet-lan-dmz \
  --s3-bucket attackbed \
  --s3-endpoint https://s3.eu-west-par.io.cloud.ovh.net \
  --s3-region eu-west-par \
  --s3-prefix test \
  --s3-profile attackbed-paris \
  --s3-public
```

The resulting keys are:

```text
s3://attackbed/test/<timestamp>/atb-fw-inet-lan-dmz.img
s3://attackbed/test/<timestamp>/Manifest.json
```

**S3 has no `current` pointer.** Save the timestamp: imports must specify
the full prefix including the release timestamp. The tool uses managed multipart
uploads. On failure, already completed images remain in the bucket; the failed
multipart transfer is normally aborted. Use a bucket lifecycle rule to clean up
multipart uploads abandoned by process interruption.

The S3 prefix and profile are optional for deployment; omit the endpoint for
Amazon S3.

### Public releases (`--s3-public`)

With `--s3-public`, every image and the `Manifest.json` are uploaded with the
`public-read` ACL, so the release is downloadable over HTTP right after the
deploy, without credentials:

```text
https://attackbed.s3.eu-west-par.io.cloud.ovh.net/test/<timestamp>/Manifest.json
```

- Read-only: anonymous users can download, but not upload or delete.
- Only objects uploaded with `--s3-public` are public; without it, releases
  stay private. Whether the bucket itself can be listed is set separately by
  the bucket ACL.
- OVHcloud does not support bucket policies, so per-object ACLs are the only
  way to publish files.
- Anyone with the URL gets the full disk images. Make sure they contain no
  credentials or other secrets before publishing.

Others can then import with only the URL (no S3 credentials):
`testbedimage import_images -u <release-url>` or `proxy_import -u <release-url>`.

## Options

| Option | Description |
| --- | --- |
| `-I, --images` | Comma-separated image names; default: `atb-videoserver-image,atb-adminpc-image,atb-attacker-image,atb-corpdns-image,atb-fw-inet-lan-dmz-image` |
| `-s, --ssh-server` | SFTP hostname (required for SFTP deployment) |
| `-P, --ssh-port` | SFTP port (default `22`) |
| `-u, --ssh-user` | SFTP username |
| `-i, --ssh-keyfile` | SSH private key path |
| `-t, --ssh-directory` | Remote parent directory (default empty) |
| `-p, --ssh-pass` | SFTP password |
| `-k, --ssh-passphrase` | Passphrase for the SSH private key |
| `--s3-bucket` | S3 bucket name (required for S3 deployment) |
| `--s3-endpoint` | S3-compatible API endpoint (e.g. OVHcloud) |
| `--s3-region` | S3 bucket region |
| `--s3-prefix` | Optional key prefix before the timestamp |
| `--s3-profile` | Optional AWS credential profile |
| `--s3-public` | Upload objects with the `public-read` ACL (anonymous, read-only download) |
| `-d, --debug` | Debug logging |

To import a deployed S3 release back into Glance, see
[Import from S3](import.md#import-from-s3-direct-upload).
