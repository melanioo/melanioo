# ProofLayer Implementation Plan (Product + Tech)

## Stack Recommendation (Cost-conscious)
- Mobile: Flutter (Android-first deployment)
- Backend API: Node.js (NestJS) or Python (FastAPI)
- Database: PostgreSQL + PostGIS
- Queue: Redis + BullMQ / Celery
- Storage: S3-compatible object storage
- Auth: Keycloak or managed Auth0/Supabase Auth
- Ledger anchoring: periodic hash anchoring to Polygon/Ethereum L2
- Observability: OpenTelemetry + Grafana

## Core Services
1. Identity Service
2. Task Service
3. Evidence Service
4. Verification Service
5. Certificate Service
6. Audit/Compliance Service

## Minimal Data Schema
### proof_events
- id (uuid)
- task_id
- user_id
- org_id
- captured_at_client
- received_at_server
- lat/lng/accuracy
- device_id_hash
- risk_score
- status

### evidence_files
- id
- proof_event_id
- type (image/video/audio)
- storage_uri
- sha256
- ai_validation_result

### chain_anchors
- id
- merkle_root
- chain
- tx_hash
- anchored_at

## Security Requirements
- End-to-end TLS
- At-rest encryption for evidence
- KMS-backed key management
- Signed upload URLs
- Role-based access control (RBAC)
- Immutable audit logs for admin actions

## Pilot Deployment Checklist
- [ ] Define legal terms and consent wording
- [ ] Set pilot SLA and success metrics
- [ ] Configure tenant, roles, and workflow templates
- [ ] Train field agents with a 1-page SOP
- [ ] Run 2-week shadow mode before enforcement
- [ ] Weekly metrics review with decision-makers

