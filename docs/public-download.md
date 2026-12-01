# Public Download from S3 (OVH)

After [deploying to S3](deploy.md#deploy-to-s3), every uploaded object is private.
These steps make a single release publicly downloadable over HTTP, **read-only**.

OVH does not support bucket policies (`get-bucket-policy` / `put-bucket-policy`
return `NotImplemented`), so public access is granted with a `public-read` ACL
on each object. Do **not** set `public-read` on the bucket itself, because that
would also allow anyone to list its contents.

## Prerequisites

- AWS CLI with an S3 profile configured (see [S3 credentials](configuration.md#s3-credentials-s3-modes-only)).
- The examples use bucket `attackbed`, prefix `test` and profile `attackbed-paris`; adjust to your setup.

## 1. Find the release timestamp

```bash
aws s3 ls s3://attackbed/test/ --endpoint-url https://s3.eu-west-par.io.cloud.ovh.net --profile attackbed-paris
```

Each `PRE <timestamp>/` line is a release; the newest is at the bottom.

## 2. Set public-read on every object of the release

Paste line by line (each line is a complete command):

```bash
TS=<timestamp>
OVH="--endpoint-url https://s3.eu-west-par.io.cloud.ovh.net --profile attackbed-paris"
KEYS=$(aws s3api list-objects-v2 --bucket attackbed --prefix "test/$TS/" --query 'Contents[].Key' --output text $OVH)
for key in $KEYS; do
echo "$key"
aws s3api put-object-acl --bucket attackbed --key "$key" --acl public-read $OVH
done
```

Each key is printed; `put-object-acl` prints nothing on success.

## 3. Verify (anonymously)

`curl` never uses AWS credentials, so these requests test public access:

```bash
BASE=https://attackbed.s3.eu-west-par.io.cloud.ovh.net/test/$TS
curl -sI $BASE/Manifest.json | head -1                                       # expect: HTTP/1.1 200 OK
curl -s -o /dev/null -w '%{http_code}\n' -X PUT --data x $BASE/hack.txt      # expect: 403 (no upload)
curl -s -o /dev/null -w '%{http_code}\n' https://attackbed.s3.eu-west-par.io.cloud.ovh.net/   # expect: 403 (no listing)
```

## What this means

- Anyone with the exact URL can download the release, read-only:
  `https://attackbed.s3.eu-west-par.io.cloud.ovh.net/test/<timestamp>/<file>`
- Nobody can upload, delete or list the bucket. The bucket ACL stays private (owner only).
- Since listing is blocked, the release URL including the timestamp must be shared.
- Only the release you ran the loop on is public. Older releases stay private, and
  **every new deploy is private until you repeat step 2** with its timestamp.
- S3 has no `current` link, so each release has its own URL.

## Using a public release

No S3 credentials are needed, only OpenStack credentials:

```bash
testbedimage manifest -u https://attackbed.s3.eu-west-par.io.cloud.ovh.net/test/<timestamp>
testbedimage import_images -u https://attackbed.s3.eu-west-par.io.cloud.ovh.net/test/<timestamp>
```

`import_images` makes OpenStack fetch the images from the URL itself, so OpenStack
needs internet access; otherwise use `proxy_import -u <url>`.

## Revoking public access

```bash
aws s3api put-object-acl --bucket attackbed --key "$key" --acl private $OVH
```

Run it in the same loop as step 2 to make the whole release private again.
