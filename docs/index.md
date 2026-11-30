# Testbedimage

Testbedimage transfers VM images between OpenStack Glance and image
repositories, with a `Manifest.json` recording filenames and checksums.

## Getting started

Follow [Installation](installation.md) and [Configuration](configuration.md).
Run the CLI from the repository root using `uv run testbedimage`.

## Transfer modes

| Command | Source | Destination | How it transfers |
| --- | --- | --- | --- |
| `deploy` | OpenStack | SFTP | Streams images; updates timestamped directory and `current` symlink |
| `deploy` | OpenStack | S3 | Streams images; timestamped prefix, **no** `current` |
| `import_images --url` | HTTP image server | OpenStack | Glance fetches the URLs (`web-download`) |
| `import_images --s3-bucket` | S3 | OpenStack | Tool streams data directly into Glance |
| `proxy_import` | HTTP image server | OpenStack | Tool downloads to local files, then uploads |

`deploy` means **export from OpenStack**; `import_images` means **import
into OpenStack**. There is currently no SFTP-to-OpenStack import command.

For clouds where Glance cannot use `web-download` (such as the OVHcloud
configuration tested for this tool), use the S3 direct-import path.
The HTTP `proxy_import` alternative uses local disk and reads each image
into memory during upload.

## Usage

- [Deploy Images (SFTP or S3)](deploy.md)
- [Import Images (HTTP or S3)](import.md)
- [List Images](list.md)
- [Delete Images](delete.md)
- [Print Manifest](manifest.md)

## License

Testbedimage is licensed under the [GPL-3.0 License](https://github.com/ait-testbed/testbedimage-tool/blob/main/LICENSE).
