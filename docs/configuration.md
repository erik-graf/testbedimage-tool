# Configuration

## OpenStack credentials

Source the OpenStack OpenRC file for the project and region you want to use.
For `deploy`, this is the **source** OpenStack project; for imports, it is the
**destination** project:

```sh
source demo-openrc.sh
```

The OpenStack configuration is required for all transfer modes. See the
[OpenStack environment variables guide](https://docs.openstack.org/python-openstackclient/latest/cli/man/openstack.html#environment-variables).

## S3 credentials (S3 modes only)

S3 uses **separate credentials** from OpenStack. The tool uses boto3's normal
credential resolution, including environment variables and AWS profiles.

To create a named profile for your OVHcloud S3 credentials:

```sh
aws configure --profile attackbed-paris
```

Use `--s3-profile attackbed-paris` in the tool, or select the profile through
`AWS_PROFILE`. Do not put access keys or secrets in command-line arguments.

For OVHcloud, set both `--s3-region` and `--s3-endpoint`:

```text
--s3-region eu-west-par
--s3-endpoint https://s3.eu-west-par.io.cloud.ovh.net
```

The S3 region is the **bucket's** region; it need not match your OpenStack
compute region. For Amazon S3, omit `--s3-endpoint`. The
`--s3-bucket` option selects the bucket and `--s3-prefix` selects the
object-key prefix (see [Deploy](deploy.md) and [Import](import.md)).

SFTP deployment uses SSH credentials instead and does not require S3 credentials.

## TLS certificates

If your OpenStack or HTTP image server uses a CA bundle that is not discovered
automatically, set `REQUESTS_CA_BUNDLE` to the appropriate certificate file:

```sh
export REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
```
