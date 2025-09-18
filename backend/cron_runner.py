import asyncio
import logging
import time
from datetime import datetime, timedelta
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import os

from database import SessionLocal
from models import User, Account
from services import MetricService
from email_service import email_service
from sqlalchemy import text

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CronService:
    def __init__(self):
        self.metric_service = MetricService()
        self.scheduler = BlockingScheduler()
        
    async def update_all_metrics(self):
        """Update metrics for all active accounts."""
        db = SessionLocal()
        try:
            # Get all active accounts
            accounts = db.query(Account).filter(Account.is_active == True).all()
            
            if not accounts:
                logger.info("No active accounts found")
                return
            
            logger.info(f"Starting metrics update for {len(accounts)} accounts")
            
            # Update price data first
            price_updated = await self.metric_service.update_price_data(db)
            if price_updated:
                logger.info("POKT price data updated")
            
            # Update system metrics
            system_updated = await self.metric_service.update_system_metrics(db)
            if system_updated:
                logger.info("System metrics updated")
            
            # Update account metrics
            successful_updates = 0
            failed_updates = 0
            
            for account in accounts:
                try:
                    success = await self.metric_service.update_account_metrics(db, account)
                    if success:
                        successful_updates += 1
                        logger.info(f"Updated metrics for account: {account.address}")
                    else:
                        failed_updates += 1
                        logger.warning(f"Failed to update metrics for account: {account.address}")
                    
                    # Small delay between accounts to avoid rate limiting
                    await asyncio.sleep(2)
                    
                except Exception as e:
                    failed_updates += 1
                    logger.error(f"Error updating account {account.address}: {str(e)}")
            
            logger.info(f"Metrics update completed: {successful_updates} successful, {failed_updates} failed")
            
            # Send notifications for users with significant rewards
            await self.send_rewards_notifications(db)
            
        except Exception as e:
            logger.error(f"Error in metrics update job: {str(e)}")
        finally:
            db.close()
    
    async def send_rewards_notifications(self, db):
        """Send email notifications for users with new rewards."""
        try:
            # Get users with accounts that have rewards today
            from models import Metric
            from datetime import date
            
            today = date.today()
            
            # This is a simplified version - in production you might want more sophisticated logic
            users_with_rewards = db.query(User).join(Account).join(Metric).filter(
                Metric.date == today,
                Metric.rewards > 0,
                User.is_active == True
            ).distinct().all()
            
            for user in users_with_rewards:
                try:
                    # Calculate total rewards for this user today
                    user_accounts = db.query(Account).filter(
                        Account.user_id == user.id,
                        Account.is_active == True
                    ).all()
                    
                    total_rewards = 0.0
                    for account in user_accounts:
                        metric = db.query(Metric).filter(
                            Metric.account_id == account.id,
                            Metric.date == today
                        ).first()
                        if metric:
                            total_rewards += metric.rewards
                    
                    if total_rewards > 0.1:  # Only notify for rewards > 0.1 POKT
                        # Get POKT price for USD calculation
                        from models import PriceData
                        latest_price = db.query(PriceData).filter(
                            PriceData.symbol == "POKT"
                        ).order_by(PriceData.created_at.desc()).first()
                        
                        usd_value = None
                        if latest_price:
                            usd_value = f"{total_rewards * latest_price.price_usd:.2f}"
                        
                        rewards_data = {
                            'total_rewards': f"{total_rewards:.2f}",
                            'usd_value': usd_value
                        }
                        
                        # Send notification email
                        success = email_service.send_rewards_notification(
                            user.email,
                            user.full_name,
                            rewards_data
                        )
                        
                        if success:
                            logger.info(f"Rewards notification sent to {user.email}")
                        else:
                            logger.warning(f"Failed to send rewards notification to {user.email}")
                
                except Exception as e:
                    logger.error(f"Error sending notification to user {user.email}: {str(e)}")
        
        except Exception as e:
            logger.error(f"Error in rewards notification job: {str(e)}")
    
    def run_metrics_update(self):
        """Wrapper to run async metrics update in sync context."""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.update_all_metrics())
            loop.close()
        except Exception as e:
            logger.error(f"Error in metrics update wrapper: {str(e)}")
    
    def start(self):
        """Start the cron scheduler."""
        logger.info("Starting WeaversNodes Cron Service")
        
        # Schedule metrics update every hour
        self.scheduler.add_job(
            self.run_metrics_update,
            CronTrigger(minute=0),  # Run at the top of every hour
            id='metrics_update',
            name='Update POKT Metrics',
            max_instances=1,
            coalesce=True
        )
        
        # Schedule price update every 15 minutes
        self.scheduler.add_job(
            self.run_price_update,
            CronTrigger(minute='*/15'),  # Run every 15 minutes
            id='price_update',
            name='Update POKT Price',
            max_instances=1,
            coalesce=True
        )
        
        logger.info("Scheduled jobs:")
        for job in self.scheduler.get_jobs():
            logger.info(f"  - {job.name} (ID: {job.id})")
        
        try:
            self.scheduler.start()
        except KeyboardInterrupt:
            logger.info("Received interrupt signal, shutting down...")
            self.scheduler.shutdown()
    
    def run_price_update(self):
        """Update only price data more frequently."""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            db = SessionLocal()
            try:
                loop.run_until_complete(self.metric_service.update_price_data(db))
                loop.run_until_complete(self.metric_service.update_system_metrics(db))
            finally:
                db.close()
            
            loop.close()
        except Exception as e:
            logger.error(f"Error in price update: {str(e)}")

def main():
    """Main entry point for the cron service."""
    logger.info("Initializing WeaversNodes Cron Service...")
    
    # Wait a bit for database to be ready
    logger.info("Waiting for database to be ready...")
    time.sleep(10)
    
    # Test database connection
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        logger.info("Database connection successful")
    except Exception as e:
        logger.error(f"Database connection failed: {str(e)}")
        logger.info("Retrying in 30 seconds...")
        time.sleep(30)
        try:
            db = SessionLocal()
            db.execute(text("SELECT 1"))
            db.close()
            logger.info("Database connection successful on retry")
        except Exception as e:
            logger.error(f"Database connection failed on retry: {str(e)}")
            return
    
    # Start cron service
    cron_service = CronService()
    cron_service.start()

if __name__ == "__main__":
    main()


