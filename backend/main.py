from fastapi import FastAPI, HTTPException, Depends, status, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import os
from datetime import datetime, timedelta, date
import logging
import asyncio
import uuid
import tempfile

from database import get_db, engine
from models import Base, User, Account, Metric, PriceData, SystemMetric, PasswordResetToken
from schemas import (
    UserCreate, UserResponse, UserUpdate, LoginRequest, TokenResponse,
    PasswordChangeRequest, PasswordResetRequest, PasswordResetConfirm,
    AccountCreate, AccountUpdate, AccountResponse, MetricResponse,
    DashboardSummary, AccountSummary, PriceDataResponse, ReportRequest
)
from auth import (
    create_access_token, verify_token, get_password_hash, verify_password,
    create_password_reset_token, verify_password_reset_token
)
from services import MetricService
from email_service import email_service
from report_service import generate_pdf_report

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="WeaversNodes API",
    description="Professional POKT Portfolio Management API",
    version="1.0.0"
)

# Add CORS middleware with most permissive settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=False,  # Disable credentials to allow wildcard origins
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

security = HTTPBearer()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize services
metric_service = MetricService()

# Dependency to get current user
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials
    user_id = verify_token(token)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    return user

@app.get("/")
async def root():
    return {
        "message": "WeaversNodes API",
        "version": "1.0.0",
        "description": "Professional POKT Portfolio Management"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

@app.get("/test-cors")
async def test_cors():
    """Test CORS endpoint"""
    return {"message": "CORS test successful", "timestamp": datetime.utcnow()}

# Authentication endpoints
@app.post("/auth/register", response_model=UserResponse)
async def register(
    user_data: UserCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        email=user_data.email,
        full_name=user_data.full_name,
        hashed_password=hashed_password,
        email_verified=True  # Auto-verify for now
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Send welcome email in background
    background_tasks.add_task(
        email_service.send_welcome_email,
        db_user.email,
        db_user.full_name
    )
    
    logger.info(f"New user registered: {user_data.email}")
    return db_user

@app.post("/auth/login", response_model=TokenResponse)
async def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == login_data.email).first()
    
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is disabled"
        )
    
    access_token = create_access_token(data={"sub": str(user.id)})
    logger.info(f"User logged in: {login_data.email}")
    
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user

@app.put("/auth/profile", response_model=UserResponse)
async def update_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user_update.full_name is not None:
        current_user.full_name = user_update.full_name
    
    if user_update.email is not None:
        # Check if email is already taken
        existing = db.query(User).filter(
            User.email == user_update.email,
            User.id != current_user.id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already taken"
            )
        current_user.email = user_update.email
    
    current_user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(current_user)
    
    return current_user

@app.post("/auth/change-password")
async def change_password(
    password_data: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify current password
    if not verify_password(password_data.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Update password
    current_user.hashed_password = get_password_hash(password_data.new_password)
    current_user.updated_at = datetime.utcnow()
    db.commit()
    
    logger.info(f"Password changed for user: {current_user.email}")
    return {"message": "Password changed successfully"}

@app.post("/auth/reset-password-request")
async def reset_password_request(
    reset_data: PasswordResetRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == reset_data.email).first()
    
    if user:
        # Create reset token
        reset_token = create_password_reset_token(user.id)
        
        # Save token to database
        db_token = PasswordResetToken(
            user_id=user.id,
            token=reset_token,
            expires_at=datetime.utcnow() + timedelta(hours=1)
        )
        db.add(db_token)
        db.commit()
        
        # Send reset email in background
        background_tasks.add_task(
            email_service.send_password_reset_email,
            user.email,
            user.full_name,
            reset_token
        )
    
    # Always return success to prevent email enumeration
    return {"message": "If the email exists, a reset link has been sent"}

@app.post("/auth/reset-password-confirm")
async def reset_password_confirm(
    reset_data: PasswordResetConfirm,
    db: Session = Depends(get_db)
):
    # Verify token
    user_id = verify_password_reset_token(reset_data.token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )
    
    # Check if token exists and is not used
    db_token = db.query(PasswordResetToken).filter(
        PasswordResetToken.token == reset_data.token,
        PasswordResetToken.used == False,
        PasswordResetToken.expires_at > datetime.utcnow()
    ).first()
    
    if not db_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )
    
    # Get user and update password
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.hashed_password = get_password_hash(reset_data.new_password)
    user.updated_at = datetime.utcnow()
    
    # Mark token as used
    db_token.used = True
    
    db.commit()
    
    logger.info(f"Password reset completed for user: {user.email}")
    return {"message": "Password reset successfully"}

# Account management endpoints
@app.get("/accounts", response_model=List[AccountResponse])
async def get_accounts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    accounts = db.query(Account).filter(
        Account.user_id == current_user.id,
        Account.is_active == True
    ).all()
    return accounts

@app.post("/accounts", response_model=AccountResponse)
async def create_account(
    account_data: AccountCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if address already exists for this user
    existing = db.query(Account).filter(
        Account.user_id == current_user.id,
        Account.address == account_data.address,
        Account.is_active == True
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account address already exists"
        )
    
    db_account = Account(
        user_id=current_user.id,
        name=account_data.name,
        address=account_data.address,
        description=account_data.description
    )
    
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    
    logger.info(f"New account created: {account_data.address} for user {current_user.email}")
    return db_account

@app.put("/accounts/{account_id}", response_model=AccountResponse)
async def update_account(
    account_id: int,
    account_update: AccountUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    account = db.query(Account).filter(
        Account.id == account_id,
        Account.user_id == current_user.id,
        Account.is_active == True
    ).first()
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    if account_update.name is not None:
        account.name = account_update.name
    
    if account_update.description is not None:
        account.description = account_update.description
    
    account.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(account)
    
    return account

@app.delete("/accounts/{account_id}")
async def delete_account(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    account = db.query(Account).filter(
        Account.id == account_id,
        Account.user_id == current_user.id,
        Account.is_active == True
    ).first()
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    # Soft delete
    account.is_active = False
    account.updated_at = datetime.utcnow()
    db.commit()
    
    logger.info(f"Account deleted: {account.address} for user {current_user.email}")
    return {"message": "Account deleted successfully"}

# Dashboard endpoints
@app.get("/dashboard/summary", response_model=DashboardSummary)
async def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get user accounts
    accounts = db.query(Account).filter(
        Account.user_id == current_user.id,
        Account.is_active == True
    ).all()
    
    if not accounts:
        return DashboardSummary(
            total_accounts=0,
            total_balance=0.0,
            total_balance_usd=0.0,
            total_staked=0.0,
            total_staked_usd=0.0,
            total_daily_rewards=0.0,
            total_weekly_rewards=0.0,
            total_monthly_rewards=0.0,
            current_height=0,
            pokt_price=0.0,
            pokt_change_24h=0.0,
            accounts=[]
        )
    
    account_ids = [acc.id for acc in accounts]
    today = date.today()
    
    # Get latest metrics for each account
    account_summaries = []
    total_balance = 0.0
    total_staked = 0.0
    total_daily_rewards = 0.0
    total_weekly_rewards = 0.0
    total_monthly_rewards = 0.0
    
    for account in accounts:
        # Get latest metric
        latest_metric = db.query(Metric).filter(
            Metric.account_id == account.id
        ).order_by(Metric.date.desc()).first()
        
        balance = latest_metric.balance if latest_metric else 0.0
        staked_balance = latest_metric.staked_balance if latest_metric else 0.0
        
        # Calculate period rewards
        daily_rewards = db.query(Metric).filter(
            Metric.account_id == account.id,
            Metric.date == today
        ).first()
        daily_rewards = daily_rewards.rewards if daily_rewards else 0.0
        
        weekly_rewards = db.query(Metric).filter(
            Metric.account_id == account.id,
            Metric.date >= today - timedelta(days=7)
        ).all()
        weekly_rewards = sum(m.rewards for m in weekly_rewards)
        
        monthly_rewards = db.query(Metric).filter(
            Metric.account_id == account.id,
            Metric.date >= today - timedelta(days=30)
        ).all()
        monthly_rewards = sum(m.rewards for m in monthly_rewards)
        
        account_summaries.append(AccountSummary(
            id=account.id,
            name=account.name,
            address=account.address,
            balance=balance,
            staked_balance=staked_balance,
            daily_rewards=daily_rewards,
            weekly_rewards=weekly_rewards,
            monthly_rewards=monthly_rewards
        ))
        
        total_balance += balance
        total_staked += staked_balance
        total_daily_rewards += daily_rewards
        total_weekly_rewards += weekly_rewards
        total_monthly_rewards += monthly_rewards
    
    # Get current height
    height_metric = db.query(SystemMetric).filter(
        SystemMetric.metric_name == "current_height"
    ).order_by(SystemMetric.created_at.desc()).first()
    current_height = int(height_metric.metric_value) if height_metric else 0
    
    # Get latest POKT price
    latest_price = db.query(PriceData).filter(
        PriceData.symbol == "POKT"
    ).order_by(PriceData.created_at.desc()).first()
    
    pokt_price = latest_price.price_usd if latest_price else 0.0
    pokt_change_24h = latest_price.change_24h if latest_price else 0.0
    
    # Calculate USD values
    total_balance_usd = total_balance * pokt_price if pokt_price > 0 else None
    total_staked_usd = total_staked * pokt_price if pokt_price > 0 else None
    
    # Update account summaries with USD values
    for summary in account_summaries:
        if pokt_price > 0:
            summary.balance_usd = summary.balance * pokt_price
            summary.staked_balance_usd = summary.staked_balance * pokt_price
    
    return DashboardSummary(
        total_accounts=len(accounts),
        total_balance=total_balance,
        total_balance_usd=total_balance_usd,
        total_staked=total_staked,
        total_staked_usd=total_staked_usd,
        total_daily_rewards=total_daily_rewards,
        total_weekly_rewards=total_weekly_rewards,
        total_monthly_rewards=total_monthly_rewards,
        current_height=current_height,
        pokt_price=pokt_price,
        pokt_change_24h=pokt_change_24h,
        accounts=account_summaries
    )

@app.post("/sync/accounts")
async def sync_account_data(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    accounts = db.query(Account).filter(
        Account.user_id == current_user.id,
        Account.is_active == True
    ).all()
    
    if not accounts:
        return {"message": "No accounts to sync"}
    
    # Add sync task to background
    background_tasks.add_task(sync_user_accounts, accounts, db)
    
    logger.info(f"Account sync initiated for user: {current_user.email}")
    return {"message": f"Syncing {len(accounts)} accounts in background"}

@app.post("/sync/price")
async def sync_price_data(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Manually trigger price and system data sync."""
    try:
        logger.info(f"Price sync initiated for user: {current_user.email}")
        
        # Update price data
        price_updated = await metric_service.update_price_data(db)
        
        # Update system metrics
        system_updated = await metric_service.update_system_metrics(db)
        
        return {
            "message": "Price and system data sync completed", 
            "price_updated": price_updated, 
            "system_updated": system_updated
        }
    
    except Exception as e:
        logger.error(f"Error initiating price sync: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to initiate price sync")

async def sync_user_accounts(accounts: List[Account], db: Session):
    """Background task to sync user accounts."""
    try:
        for account in accounts:
            success = await metric_service.update_account_metrics(db, account)
            if success:
                logger.info(f"Synced account: {account.address}")
            else:
                logger.warning(f"Failed to sync account: {account.address}")
            
            # Small delay between accounts
            await asyncio.sleep(1)
        
        # Update system metrics (including current height) after syncing accounts
        logger.info("Starting system metrics update after account sync")
        system_updated = await metric_service.update_system_metrics(db)
        if system_updated:
            logger.info("System metrics updated during account sync")
        else:
            logger.warning("Failed to update system metrics during account sync")
        
    except Exception as e:
        logger.error(f"Error in background sync: {str(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")

# Metrics endpoints
@app.get("/metrics/historical", response_model=List[MetricResponse])
async def get_historical_metrics(
    account_id: Optional[int] = None,
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Build query
    query = db.query(Metric).join(Account).filter(
        Account.user_id == current_user.id,
        Account.is_active == True,
        Metric.date >= date.today() - timedelta(days=days)
    )
    
    if account_id:
        query = query.filter(Metric.account_id == account_id)
    
    metrics = query.order_by(Metric.date.desc()).all()
    return metrics

@app.get("/price/current", response_model=PriceDataResponse)
async def get_current_price(db: Session = Depends(get_db)):
    latest_price = db.query(PriceData).filter(
        PriceData.symbol == "POKT"
    ).order_by(PriceData.created_at.desc()).first()
    
    if not latest_price:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Price data not available"
        )
    
    return latest_price

# Reports endpoints
@app.post("/reports/generate")
async def generate_report(
    report_request: ReportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        # Get dashboard summary
        dashboard_data = await get_dashboard_summary(current_user, db)
        
        # Get historical metrics based on filter
        if report_request.time_filter == "daily":
            days = 1
        elif report_request.time_filter == "weekly":
            days = 7
        elif report_request.time_filter == "monthly":
            days = 30
        else:  # all
            days = 365
        
        historical_metrics = await get_historical_metrics(
            account_id=None,
            days=days,
            current_user=current_user,
            db=db
        )
        
        # Get price data
        price_data = await get_current_price(db)
        
        # Generate PDF
        pdf_path = generate_pdf_report(
            user_name=current_user.full_name,
            dashboard_data=dashboard_data,
            historical_data=historical_metrics,
            price_data=price_data,
            time_filter=report_request.time_filter
        )
        
        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename=f"WeaversNodes_Report_{report_request.time_filter}_{datetime.now().strftime('%Y%m%d')}.pdf"
        )
        
    except Exception as e:
        logger.error(f"Error generating report: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate report"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)