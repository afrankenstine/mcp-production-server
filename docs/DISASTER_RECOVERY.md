# Disaster Recovery Plan

## Recovery Time Objective (RTO): 1 hour
## Recovery Point Objective (RPO): 1 day

### Scenarios

#### Scenario 1: Service Crashed
**Detection**: Health checks fail, Kubernetes restarts pod
**MTTR**: <1 minute (automatic restart)
**Recovery**: Kubernetes handles automatically

#### Scenario 2: Database Corruption
**Detection**: Query errors, data integrity checks fail
**MTTR**: <30 minutes
**Recovery**:
1. Alert fires, on-call engineer notified
2. Stop all MCP server connections
3. Restore database from most recent clean backup
4. Run integrity checks
5. Resume MCP server

#### Scenario 3: Complete Data Loss
**Detection**: Database completely unavailable
**MTTR**: 1-4 hours
**Recovery**:
1. Provision new database instance
2. Restore from S3 backup
3. Perform verification
4. Redirect MCP servers to new database

#### Scenario 4: Corrupted Redis Cache
**Detection**: Cache operations failing
**MTTR**: <5 minutes
**Recovery**:
1. Flush Redis (data is cache, not authoritative)
2. Clear cache keys
3. Cache will rebuild on first requests

### Regular Testing
- Monthly backup restore test
- Quarterly full disaster recovery drill
- Runbook update after each incident

### Backup Schedule
- Database: Daily at 2 AM UTC
- Configuration: On each deployment
- Retention: 30 days

## Runbooks

### Database Recovery

**Prerequisites:**
- Access to S3 backups
- Database credentials
- kubectl access (for K8s deployments)

**Steps:**

1. **Identify backup to restore:**
```bash
aws s3 ls s3://mcp-backups/postgres/ | sort -r | head -1
```

2. **Scale down MCP servers:**
```bash
kubectl scale deployment mcp-server --replicas=0 -n production
```

3. **Run restore script:**
```bash
python scripts/backup.py restore --backup-file=backup-2024-12-10.sql
```

4. **Verify data integrity:**
```bash
psql -h <host> -U <user> -d mcp_db -c "SELECT COUNT(*) FROM customers;"
```

5. **Scale up MCP servers:**
```bash
kubectl scale deployment mcp-server --replicas=3 -n production
```

6. **Monitor for issues:**
```bash
kubectl logs -f deployment/mcp-server -n production
```

### Redis Cache Recovery

**Prerequisites:**
- Redis access
- kubectl access

**Steps:**

1. **Flush Redis:**
```bash
redis-cli FLUSHALL
```

2. **Verify flush:**
```bash
redis-cli DBSIZE
```

3. **Monitor cache rebuild:**
```bash
# Watch cache hit/miss metrics in Grafana
```

## Contact Information

**On-Call Engineer**: [Phone/Slack]
**Escalation**: [Manager contact]
**AWS Account**: [Account ID]
**Database Admin**: [Contact]

## Post-Incident

1. Document what happened
2. Update runbooks if needed
3. Schedule post-mortem meeting
4. Implement preventive measures
5. Test recovery procedures
