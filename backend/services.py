import httpx
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, date, timedelta
from sqlalchemy.orm import Session
from models import Account, Metric, PriceData, SystemMetric
import asyncio

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class POKTService:
    def __init__(self):
        self.api_base = "https://shannon-grove-api.mainnet.poktroll.com"
        self.timeout = 30.0
        
    async def get_account_balance(self, address: str) -> Optional[float]:
        """Get account balance from POKT API."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Try cosmos bank balance endpoint
                url = f"{self.api_base}/cosmos/bank/v1beta1/balances/{address}"
                response = await client.get(url)
                
                if response.status_code == 200:
                    data = response.json()
                    if "balances" in data:
                        for balance in data["balances"]:
                            if balance.get("denom") == "upokt":
                                # Convert uPOKT to POKT (divide by 1,000,000)
                                return float(balance.get("amount", 0)) / 1_000_000
                    return 0.0
                else:
                    logger.warning(f"Failed to get balance for {address}: {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error fetching balance for {address}: {str(e)}")
            return None
    
    async def get_staked_balance(self, address: str) -> Optional[float]:
        """Get staked balance from POKT API."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Try cosmos staking delegations endpoint
                url = f"{self.api_base}/cosmos/staking/v1beta1/delegations/{address}"
                response = await client.get(url)
                
                if response.status_code == 200:
                    data = response.json()
                    total_staked = 0.0
                    
                    if "delegation_responses" in data:
                        for delegation in data["delegation_responses"]:
                            if "balance" in delegation and "amount" in delegation["balance"]:
                                # Convert uPOKT to POKT
                                amount = float(delegation["balance"]["amount"]) / 1_000_000
                                total_staked += amount
                    
                    return total_staked
                else:
                    logger.warning(f"Failed to get staked balance for {address}: {response.status_code}")
                    return 0.0
                    
        except Exception as e:
            logger.error(f"Error fetching staked balance for {address}: {str(e)}")
            return 0.0
    
    async def get_current_height(self) -> Optional[int]:
        """Get current block height."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                url = f"{self.api_base}/cosmos/base/tendermint/v1beta1/blocks/latest"
                response = await client.get(url)
                
                if response.status_code == 200:
                    data = response.json()
                    if "block" in data and "header" in data["block"]:
                        return int(data["block"]["header"]["height"])
                    return None
                else:
                    logger.warning(f"Failed to get current height: {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error fetching current height: {str(e)}")
            return None

class PriceService:
    def __init__(self):
        self.coingecko_api = "https://api.coingecko.com/api/v3"
        self.timeout = 15.0
        
    async def get_pokt_price(self) -> Optional[Dict[str, float]]:
        """Get POKT price from CoinGecko."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                url = f"{self.coingecko_api}/simple/price"
                params = {
                    "ids": "pocket-network",
                    "vs_currencies": "usd",
                    "include_24hr_change": "true",
                    "include_market_cap": "true",
                    "include_24hr_vol": "true"
                }
                
                response = await client.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    pokt_data = data.get("pocket-network", {})
                    
                    return {
                        "price_usd": pokt_data.get("usd", 0.0),
                        "change_24h": pokt_data.get("usd_24h_change", 0.0),
                        "market_cap": pokt_data.get("usd_market_cap"),
                        "volume_24h": pokt_data.get("usd_24h_vol")
                    }
                else:
                    logger.warning(f"Failed to get POKT price: {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error fetching POKT price: {str(e)}")
            return None

class MetricService:
    def __init__(self):
        self.pokt_service = POKTService()
        self.price_service = PriceService()
    
    async def update_account_metrics(self, db: Session, account: Account) -> bool:
        """Update metrics for a single account."""
        try:
            # Get current data
            balance = await self.pokt_service.get_account_balance(account.address)
            staked_balance = await self.pokt_service.get_staked_balance(account.address)
            current_height = await self.pokt_service.get_current_height()
            
            if balance is None:
                logger.warning(f"Could not fetch balance for account {account.address}")
                return False
            
            today = date.today()
            
            # Check if metric already exists for today
            existing_metric = db.query(Metric).filter(
                Metric.account_id == account.id,
                Metric.date == today
            ).first()
            
            # Calculate rewards (difference from yesterday)
            yesterday = today - timedelta(days=1)
            yesterday_metric = db.query(Metric).filter(
                Metric.account_id == account.id,
                Metric.date == yesterday
            ).first()
            
            rewards = 0.0
            if yesterday_metric:
                rewards = max(0.0, balance - yesterday_metric.balance)
            
            if existing_metric:
                # Update existing metric
                existing_metric.balance = balance
                existing_metric.staked_balance = staked_balance or 0.0
                existing_metric.rewards = rewards
                existing_metric.block_height = current_height or 0
                existing_metric.updated_at = datetime.utcnow()
            else:
                # Create new metric
                new_metric = Metric(
                    account_id=account.id,
                    date=today,
                    balance=balance,
                    staked_balance=staked_balance or 0.0,
                    rewards=rewards,
                    block_height=current_height or 0
                )
                db.add(new_metric)
            
            db.commit()
            logger.info(f"Updated metrics for account {account.address}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating metrics for account {account.address}: {str(e)}")
            db.rollback()
            return False
    
    async def update_price_data(self, db: Session) -> bool:
        """Update POKT price data."""
        try:
            price_data = await self.price_service.get_pokt_price()
            
            if price_data:
                new_price = PriceData(
                    symbol="POKT",
                    price_usd=price_data["price_usd"],
                    change_24h=price_data["change_24h"],
                    market_cap=price_data.get("market_cap"),
                    volume_24h=price_data.get("volume_24h")
                )
                db.add(new_price)
                db.commit()
                
                logger.info(f"Updated POKT price: ${price_data['price_usd']:.6f}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error updating price data: {str(e)}")
            db.rollback()
            return False
    
    async def update_system_metrics(self, db: Session) -> bool:
        """Update system-wide metrics."""
        try:
            current_height = await self.pokt_service.get_current_height()
            
            if current_height:
                # Update or create system metric for block height
                existing = db.query(SystemMetric).filter(
                    SystemMetric.metric_name == "current_height"
                ).first()
                
                if existing:
                    existing.metric_value = str(current_height)
                    existing.created_at = datetime.utcnow()
                else:
                    new_metric = SystemMetric(
                        metric_name="current_height",
                        metric_value=str(current_height)
                    )
                    db.add(new_metric)
                
                db.commit()
                logger.info(f"Updated system metrics - Height: {current_height}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error updating system metrics: {str(e)}")
            db.rollback()
            return False