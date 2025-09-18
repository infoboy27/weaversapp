from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List
from datetime import datetime, date

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    full_name: str

class UserCreate(UserBase):
    password: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v

class UserResponse(UserBase):
    id: int
    is_active: bool
    email_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None

# Authentication schemas
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str
    
    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < 8:
            raise ValueError('New password must be at least 8 characters long')
        return v

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str
    
    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < 8:
            raise ValueError('New password must be at least 8 characters long')
        return v

# Account schemas
class AccountBase(BaseModel):
    name: str
    address: str
    description: Optional[str] = None

class AccountCreate(AccountBase):
    @validator('address')
    def validate_address(cls, v):
        if not v.startswith('pokt1') or len(v) != 43:
            raise ValueError('Invalid POKT address format')
        return v

class AccountUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class AccountResponse(AccountBase):
    id: int
    user_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Metric schemas
class MetricBase(BaseModel):
    balance: float
    staked_balance: float
    rewards: float
    block_height: int

class MetricCreate(MetricBase):
    account_id: int
    date: date

class MetricResponse(MetricBase):
    id: int
    account_id: int
    date: date
    created_at: datetime
    
    class Config:
        from_attributes = True

# Dashboard schemas
class AccountSummary(BaseModel):
    id: int
    name: str
    address: str
    balance: float
    balance_usd: Optional[float] = None
    staked_balance: float
    staked_balance_usd: Optional[float] = None
    daily_rewards: float
    weekly_rewards: float
    monthly_rewards: float

class DashboardSummary(BaseModel):
    total_accounts: int
    total_balance: float
    total_balance_usd: Optional[float] = None
    total_staked: float
    total_staked_usd: Optional[float] = None
    total_daily_rewards: float
    total_weekly_rewards: float
    total_monthly_rewards: float
    current_height: int
    pokt_price: Optional[float] = None
    pokt_change_24h: Optional[float] = None
    accounts: List[AccountSummary]

# Price data schemas
class PriceDataResponse(BaseModel):
    symbol: str
    price_usd: float
    change_24h: float
    market_cap: Optional[float] = None
    volume_24h: Optional[float] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Report schemas
class ReportRequest(BaseModel):
    time_filter: str = "monthly"  # daily, weekly, monthly, all
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    account_ids: Optional[List[int]] = None

class ReportData(BaseModel):
    summary: DashboardSummary
    historical_data: List[MetricResponse]
    price_data: List[PriceDataResponse]


