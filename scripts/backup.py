#!/usr/bin/env python3
"""
Database backup script
Run daily via cron: 0 2 * * * /path/to/backup.py
"""

import asyncio
import subprocess
import datetime
import logging
import boto3
from pathlib import Path
from src.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BackupManager:
    """Manage database backups"""
    
    def __init__(self):
        self.s3 = boto3.client('s3')
        self.backup_bucket = "mcp-backups"
    
    async def backup_database(self) -> str:
        """Create database backup"""
        
        # Parse database URL
        from urllib.parse import urlparse
        parsed = urlparse(settings.DATABASE_URL)
        
        host = parsed.hostname
        port = parsed.port or 5432
        db_name = parsed.path.lstrip('/')
        user = parsed.username
        password = parsed.password
        
        # Timestamp for backup filename
        timestamp = datetime.datetime.now().isoformat()
        filename = f"backup-{timestamp}.sql"
        filepath = Path("/tmp") / filename
        
        try:
            # Run pg_dump
            cmd = [
                "pg_dump",
                f"--host={host}",
                f"--port={port}",
                f"--username={user}",
                f"--file={filepath}",
                db_name
            ]
            
            env = {"PGPASSWORD": password}
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                env=env,
                timeout=3600
            )
            
            if result.returncode != 0:
                raise Exception(f"pg_dump failed: {result.stderr.decode()}")
            
            logger.info(f"Database backup created: {filepath}")
            
            # Upload to S3
            self._upload_to_s3(filepath, filename)
            
            # Cleanup local backup
            filepath.unlink()
            
            logger.info(f"Backup uploaded to S3: {filename}")
            
            return filename
        
        except Exception as e:
            logger.error(f"Backup failed: {str(e)}")
            raise
    
    def _upload_to_s3(self, filepath: Path, filename: str):
        """Upload backup to S3"""
        
        self.s3.upload_file(
            str(filepath),
            self.backup_bucket,
            f"postgres/{filename}"
        )
    
    async def restore_from_backup(self, backup_filename: str):
        """Restore database from backup"""
        
        logger.info(f"Restoring from backup: {backup_filename}")
        
        # Download from S3
        filepath = Path("/tmp") / backup_filename
        
        self.s3.download_file(
            self.backup_bucket,
            f"postgres/{backup_filename}",
            str(filepath)
        )
        
        # Parse database URL
        from urllib.parse import urlparse
        parsed = urlparse(settings.DATABASE_URL)
        
        host = parsed.hostname
        port = parsed.port or 5432
        db_name = parsed.path.lstrip('/')
        user = parsed.username
        password = parsed.password
        
        try:
            # Drop and recreate database
            cmd_drop = [
                "psql",
                f"--host={host}",
                f"--port={port}",
                f"--username={user}",
                f"--command=DROP DATABASE IF EXISTS {db_name};"
            ]
            
            env = {"PGPASSWORD": password}
            subprocess.run(cmd_drop, capture_output=True, env=env)
            
            cmd_create = [
                "psql",
                f"--host={host}",
                f"--port={port}",
                f"--username={user}",
                f"--command=CREATE DATABASE {db_name};"
            ]
            
            subprocess.run(cmd_create, capture_output=True, env=env)
            
            # Restore
            cmd_restore = [
                "psql",
                f"--host={host}",
                f"--port={port}",
                f"--username={user}",
                f"--file={filepath}",
                db_name
            ]
            
            result = subprocess.run(
                cmd_restore,
                capture_output=True,
                env=env,
                timeout=3600
            )
            
            if result.returncode != 0:
                raise Exception(f"psql restore failed: {result.stderr.decode()}")
            
            logger.info("Database restored successfully")
            
            # Cleanup
            filepath.unlink()
        
        except Exception as e:
            logger.error(f"Restore failed: {str(e)}")
            raise

async def main():
    """Main backup routine"""
    
    manager = BackupManager()
    await manager.backup_database()

if __name__ == "__main__":
    asyncio.run(main())
