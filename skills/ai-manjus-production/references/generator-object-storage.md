# Generator Object Storage and H3 API Contract

## API-only production path

Use this path when KIE, ZOS, and Generator H3 APIs are available. Browser UI is not required.

1. Generate or edit the still through KIE API.
2. Download it to `03_图片母资产/` and record provider task ID, prompt version, references, and local path.
3. Run image QC. Only a selected `qc_passed` version may continue.
4. Upload that local file to ZOS under `manju/<project-id>/generated/images/`.
5. Create a short-lived presigned GET URL for H3 input; do not save the URL in project documents.
6. Submit `POST <GENERATOR_API_URL>/api/h3/jobs` with `X-Internal-Secret`, then poll `GET /api/h3/jobs/<id>`.
7. Download the completed result immediately to `04_视频镜头/E##/原始生成/`, log it as `downloaded_pending_qc`, then run QC-1.
8. Do not assume the direct H3 API response is already durably stored in ZOS. Local download is mandatory; upload the result separately only when the project needs a cloud copy.

H3 request defaults: 9:16, 4–10 integer seconds, first-frame mode when an approved opening still exists, `1.0mp`, 20 steps, `pruned_int8`, native audio enabled, random seed recorded. Split longer source shots into `P01`, `P02`, and later parts before submission. Submit sequentially when the H3 service exposes a single queue.

## ZOS credentials

Prefer an isolated regular credential file with mode `0600` over copying secrets into a project or ordinary `.env` file. The current Generator migration format contains a `ctyunZos` object with bucket, access key ID, and secret access key. A local API script may read it in memory after validating file type, permissions, expected account/bucket, and `deleteAllowed`; it must never print, copy, commit, or write those values into logs.

If `ZOS_*` environment variables are already configured, they may be used instead. Do not silently substitute legacy `OSS_*` credentials for ZOS credentials. Generator's authenticated upload-policy endpoint may retain a legacy `oss-policy` route name while selecting ZOS internally; use it only when an authenticated API session is available.

## Object keys

Use the generated-media prefix:

```text
manju/<project-id>/generated/
```

| Content | Object key area |
|---|---|
| KIE image outputs and selected references | `generated/images/` |
| H3 raw or cloud-cached clips | `generated/video/` |
| TTS, temporary mixes, preview renders | `generated/audio/`, `generated/renders/` |
| Script, asset IDs, generation log, QC/edit manifest | local project `00–08` docs only |

Do not place final releases in the generated prefix. If a final release needs object storage, upload it only after an explicit retention choice to:

```text
manju/<project-id>/archive/final/
```

## Minimum upload record

Every generated-media record contains:

```text
object_key, source_id, content_type, uploaded_at, local_path, status
```

When a retention policy is confirmed, also record `lifecycle` and `expires_at`. A re-generated or re-uploaded file receives a new versioned object key; never use a signed URL as the asset identifier.

## Optional retention policy

`GC-30D` is an optional project policy, not a prerequisite for production. If requested and confirmed, apply it only to `manju/<project-id>/generated/`, calculate `expires_at` as upload time plus 30 calendar days, and keep all source-of-truth documents and selected local media outside object-store deletion concerns.

## Configuration boundary

Configure any lifecycle rule in Generator's object-storage console or supported storage API. Object metadata such as `lifecycle=GC-30D` expresses intent but does not itself prove automatic deletion. Do not claim a lifecycle rule is active until provider configuration is confirmed. Missing or unverified lifecycle configuration must not block KIE generation, H3 submission, local download, or QC.
