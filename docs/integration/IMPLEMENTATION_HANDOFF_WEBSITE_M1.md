# Implementation handoff — Website -> Canonical M1 adapter

DO NOT rebuild the website.

The standalone WERKcrew website frontend is already prepared for one endpoint:

POST /api/intake/website

Read first:
- `integration/WEBSITE_INTAKE_ADAPTER_CONTRACT.md`
- current repo `src/werkcrew_ai/intake/models.py`
- current repo `src/werkcrew_ai/intake/normalization.py`
- current repo `src/werkcrew_ai/intake/lifecycle.py`
- current repo `src/werkcrew_ai/api/app.py`

Goal:
Implement the thinnest deterministic trusted adapter that maps
`website-intake-v1` into the existing frozen canonical M1 lifecycle.

Hard constraints:
- Do not change frozen M1 semantics merely to fit the website.
- Browser cannot choose job_id, verification state, provenance authority or server time.
- `client_submission_id` is the M1 ingress idempotency key.
- Replays of the same client_submission_id must remain idempotent.
- Generate/derive a stable server-side job_id from that idempotency identity.
- Preserve the entire website payload in `raw_payload`.
- Map only explicit current M1 facts; never infer missing facts.
- Customer facts are UNVERIFIED.
- Return the canonical created job ID to the website as `job_request_id`.
- Add focused adapter tests plus one end-to-end API integration test.
- If photo persistence is not implemented, do not silently discard uploaded files:
  either reject requests containing photos with a clear typed response or implement durable evidence storage.

Success proof:
Website submission -> HTTP adapter -> M1 JOB_CREATED -> job visible from canonical repository/read path.

Do not touch unrelated M2/M3 work.
