# Importing Images

`import_images` imports image entries listed in a repository's
`Manifest.json` into the **currently configured OpenStack project**.
The transfer method depends on the source.

| Command | Source | Upload method | Notes |
| --- | --- | --- | --- |
| `import_images --url` | HTTP | Glance `web-download` | Glance must be able to fetch the URL |
| `import_images --s3-bucket` | S3 | Direct streaming upload to Glance | Works with private buckets using S3 credentials |
| `proxy_import --url` | HTTP | Local download, then direct Glance upload | Uses local disk **and** memory |

SFTP is supported as a **deployment destination**, not as an import source.

## Import from HTTP (Glance web-download)

```sh
uv run testbedimage import_images \
  --url https://aecidimages.ait.ac.at/current \
  -I atb-fw-inet-lan-dmz
```

This downloads the manifest through the tool, then asks **Glance itself** to
fetch each image URL. It does not upload image bytes through your computer.
The default URL is `https://aecidimages.ait.ac.at/current`. This method
requires the target OpenStack's `web-download` capability and network access
to the image server. It is not available in the tested OVHcloud setup.

Omit `-I` to import **every image in the manifest**. With `-I`, provide
comma-separated manifest names with or without the `.img` suffix.

## Import from S3 (direct upload)

First configure [S3 credentials](configuration.md#s3-credentials-s3-modes-only).
For S3, the tool reads the manifest and image objects with boto3 and streams
the image data directly to Glance, checking the recorded size and checksums.
Glance does not need access to the S3 endpoint itself.

```sh
uv run testbedimage import_images \
  -I atb-fw-inet-lan-dmz \
  --s3-bucket attackbed \
  --s3-endpoint https://s3.eu-west-par.io.cloud.ovh.net \
  --s3-region eu-west-par \
  --s3-prefix 'test/<timestamp>' \
  --s3-profile attackbed-paris
```

**`--s3-prefix` is required for imports and must include the exact timestamp
of a release**, such as `test/2026-10-14T15:30:00`. Unlike SFTP, S3 does
not maintain a `current` pointer. Importing does not modify or delete the S3
objects. OpenStack image names omit the `.img` extension.

Use `-I name1,name2` to select images, or omit it to import all entries.

## Import from HTTP without web-download (proxy_import)

If Glance cannot fetch HTTP URLs, the existing `proxy_import` command uploads
images through the client instead:

```sh
mkdir -p /tmp/testbed-images
uv run testbedimage proxy_import \
  --url https://aecidimages.ait.ac.at/current \
  --local-path /tmp/testbed-images
```

**Resource limitation:** `proxy_import` first downloads each image to
`--local-path`, then currently reads the entire file into RAM before
uploading it to Glance. It imports every image in the manifest and does not
have an `-I` option. Use the S3 direct-import path for large images when
possible.

## Options

`import_images`:

| Option | Description |
| --- | --- |
| `-u, --url` | HTTP image repository URL (default `https://aecidimages.ait.ac.at/current`) |
| `-I, --images` | Comma-separated names from `Manifest.json` (default: all) |
| `--s3-bucket` | S3 bucket; selects S3 import rather than HTTP |
| `--s3-endpoint` | S3-compatible API endpoint |
| `--s3-region` | S3 bucket region |
| `--s3-prefix` | **Required for S3 imports**; includes release timestamp |
| `--s3-profile` | Optional AWS credential profile |
| `-d, --debug` | Debug logging |

`proxy_import` accepts `-u, --url`, `-L, --local-path` (default: current
directory), and `-d, --debug`.
