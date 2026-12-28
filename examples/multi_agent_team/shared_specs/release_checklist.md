# Production Release Checklist
- All integration tests green on staging environment.
- Canary rollout at 10% traffic for 15 minutes before full promotion.
- Rollback command verified before tagging `vX.Y.Z`.
