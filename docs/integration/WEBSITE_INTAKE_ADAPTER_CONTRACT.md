# WERKcrew Website Intake Adapter Contract v1

Status: FRONTEND-READY / BACKEND ADAPTER NOT YET IMPLEMENTED

The public website is intentionally a separate frontend. It must not write directly to M1 tables.
A thin trusted server-side adapter accepts the website submission and translates it into the
existing canonical M1 lifecycle operation.

## HTTP boundary

Target endpoint:

`POST /api/intake/website`

Content-Type:

`multipart/form-data`

Required form part:

- `payload_json`: UTF-8 JSON string using `website-intake-v1`.

Optional file parts:

- `photos`: zero or more uploaded image files.

The website currently remains in `intakeMode: "demo"`. Change it to `"live"` only after
this endpoint exists and passes the integration tests.

## Website payload

```json
{
  "contract_version": "website-intake-v1",
  "client_submission_id": "UUID",
  "intake_source": "WEBSITE",
  "submitted_at_client": "2026-09-11T10:30:00.000Z",
  "client": {
    "full_name": "Jane Customer",
    "phone": "+49...",
    "email": "jane@example.com",
    "preferred_contact_channel": "PHONE"
  },
  "job": {
    "address": "Example Str. 1",
    "city": "Berlin",
    "postal_code": "10115",
    "services": [
      {
        "sku": "tile.wall",
        "name": "Wall tiling",
        "quantity": 20,
        "unit": "m²"
      }
    ],
    "description": "Retile bathroom walls.",
    "desired_start_date": "2026-09-20",
    "hard_deadline": null,
    "flexibility": "FLEXIBLE",
    "delivery_preference": "NO_PREFERENCE",
    "materials": "WERKCREW",
    "known_issues": [],
    "access_note": null,
    "additional_notes": null
  },
  "evidence": {
    "photo_file_names": [],
    "photo_count": 0
  },
  "indicative_estimate": {
    "low_eur": 1100,
    "high_eur": 1300,
    "partial": false,
    "pending_services": []
  },
  "consent": true
}
```

## Mapping into existing canonical M1

The adapter SHOULD create a `CreateJobOperation` and call
`CanonicalM1LifecycleService.execute(...)`.

Recommended deterministic mapping:

- `M1OperationEnvelope.operation_kind` = `CREATE_JOB`
- `source_namespace` = `website:public-v1`
- `ingress_event_id` = website `client_submission_id`
- `actor_id` = `website-intake-adapter`
- `actor_source` = `WERKCREW_APPLICATION`
- `occurred_at` = `None` (do not trust browser clock as authoritative)
- `received_at` = server UTC time
- `job_id` = deterministic/server-controlled ID derived from `client_submission_id`
- `conversation_id` = `None`
- `CanonicalJobIntake.intake_source` = `WEBSITE`
- `raw_text` = customer's `job.description`
- `raw_payload` = canonical JSON of the complete website payload

Map current M1 facts:

- `CLIENT_REFERENCE` <- `client_submission_id`
- `CLIENT_NAME` <- `client.full_name`
- `ADDRESS` <- street + postal code + city
- `PHONE` <- `client.phone`
- `EMAIL` <- `client.email` when present
- `SCOPE` <- deterministic structured string / canonical JSON built from selected services,
  quantities and customer description
- `MATERIALS` <- `job.materials`
- `PREFERRED_CONTACT_CHANNEL` <- `client.preferred_contact_channel`

All customer-submitted facts enter as `UNVERIFIED`.
Do not infer missing values.

## Why the client_submission_id matters

M1 requires an idempotency key (`ingress_event_id`).
The browser now creates one stable `client_submission_id` per in-progress submission.
A retry of the same request must map to the same M1 operation identity.

The adapter must also derive a stable job ID for a repeated `client_submission_id`;
otherwise a retry would change the operation fingerprint and correctly become a conflict.

## Response contract

Success / idempotent replay:

```json
{
  "job_request_id": "job-web-...",
  "outcome": "JOB_CREATED",
  "status": "RECEIVED"
}
```

Recommended HTTP status: 200 or 201.

Validation failure: 422.

Idempotency/event conflict: 409.

Unexpected server failure: 500.

The website displays `job_request_id` returned by the adapter.

## Photos

The browser transport is already prepared to send selected photo files in the same multipart request.
Current frozen M1 facts do NOT define attachment storage.

Before switching the website to live:
- either implement durable attachment/evidence storage and link the stored references to the job,
- or temporarily disable photo upload.

Do NOT accept uploaded bytes and silently discard them.

## Security / public endpoint minimum

Before internet exposure:
- request body/file-size limits,
- image MIME allowlist,
- filename sanitization,
- rate limiting,
- CORS restricted to the public WERKcrew website origin,
- no client-controlled `job_id`, server timestamps, verification state or provenance authority,
- HTTPS.

## End-to-end acceptance test

One successful end-to-end path must prove:

Website `Submit Job Request`
-> `POST /api/intake/website`
-> adapter creates M1 `CreateJobOperation`
-> M1 result is `JOB_CREATED`
-> returned `job_request_id` is displayed on the website
-> the new canonical job is visible in the WERKcrew operational view.

Only after that test passes set `intakeMode: "live"`.
