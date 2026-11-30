# testbedimage-tool

Transfer VM images between OpenStack Glance and an image repository. The tool
uses `Manifest.json` to record image filenames, formats, sizes, and checksums.

| Command | Source | Destination | Method |
| --- | --- | --- | --- |
| `deploy` | OpenStack Glance | SFTP server | Stream to timestamped directory |
| `deploy` | OpenStack Glance | S3-compatible bucket | Stream using managed multipart uploads |
| `import_images` | HTTP image repository | OpenStack Glance | Glance `web-download` |
| `import_images` | S3-compatible bucket | OpenStack Glance | Direct, client-streamed upload |
| `proxy_import` | HTTP image repository | OpenStack Glance | Download to local disk, then upload |

SFTP is a **deployment destination**, not an import source. `proxy_import`
requires local disk space and currently loads each image into memory for upload.

## Getting started

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run
from the repository root:

```sh
git clone https://github.com/ait-testbed/testbedimage-tool.git
cd testbedimage-tool
source myproject-openrc.sh  # source OpenStack credentials for the target project
uv run testbedimage --help
```

For S3, configure separate S3 credentials as described in
[Configuration](docs/configuration.md).

## Example: OpenStack to S3 and back

Export one image from OpenStack to an OVHcloud S3 bucket:

```sh
uv run testbedimage deploy -I atb-fw-inet-lan-dmz \
  --s3-bucket attackbed \
  --s3-endpoint https://s3.eu-west-par.io.cloud.ovh.net \
  --s3-region eu-west-par \
  --s3-prefix test \
  --s3-profile attackbed-paris
```

This creates `s3://attackbed/test/<timestamp>/` containing the image and
`Manifest.json`. To import into the currently configured OpenStack project,
supply that **exact timestamp**:

```sh
uv run testbedimage import_images -I atb-fw-inet-lan-dmz \
  --s3-bucket attackbed \
  --s3-endpoint https://s3.eu-west-par.io.cloud.ovh.net \
  --s3-region eu-west-par \
  --s3-prefix 'test/<timestamp>' \
  --s3-profile attackbed-paris
```

## Documentation

- [Installation](docs/installation.md) and [Configuration](docs/configuration.md)
- [Deploy to SFTP or S3](docs/deploy.md)
- [Import from HTTP or S3](docs/import.md)
- [Published documentation](https://ait-testbed.github.io/testbedimage-tool/)

## License

[GPL-3.0](LICENSE)
