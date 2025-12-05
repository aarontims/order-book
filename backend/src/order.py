from dataclasses import dataclass
from enum import Enum
from typing import Optional
import uuid
from datetime import datetime

class Side(Enum):
    BUY = "BUY"
    SELL = "SELL"

class OrderType(Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"

class OrderStatus(Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

@dataclass
class User:
    user_id: str
    username: str
    cent_cash_balance: int
    cent_daily_pnl: int
    positions: dict[str, int]  # symbol to quantity mapping

    def can_place_order(
        self,
        side: Side,
        symbol: str,
        quantity: int,
        cent_price: int
    ) -> bool:
        """
        Validates if the user can place the order based on their balance and positions.
        Args:
            side: BUY or SELL
            symbol: Trading symbol
            quantity: Number of shares
            cent_price: Price in cents
        Returns:
            bool: True if the user can place the order, False otherwise
        """
        if side == Side.BUY:
            required_cent_cash_balance = cent_price * quantity
            if self.cent_cash_balance < required_cent_cash_balance:
                return False
            
        elif side == Side.SELL:
            current_position = self.positions.get(symbol, 0)
            if current_position < quantity:
                return False
            
        if quantity <= 0 or cent_price <= 0:
            return False
        
        return True

@dataclass
class Order:
    order_id: str
    side: Side
    cent_price: Optional[int] # None for market orders
    quantity: int
    symbol: str
    order_type: OrderType
    timestamp: datetime
    user: User
    order_status: OrderStatus = OrderStatus.PENDING

    @classmethod
    def create_limit_order(cls, side: Side, cent_price: int, quantity: int, user: User, symbol: str) -> 'Order':
        """
        Factory method with comprehensive validation including user checks.
        
        Args:
            side: BUY or SELL
            cent_price: Limit price in cents (must be positive)
            quantity: Number of shares
            user: User object placing the order (validated for permissions)
            symbol: Trading symbol (default: AAPL)
        
        Returns:
            Order: Validated limit order ready for processing
        
        Raises:
            ValueError: If user cannot place the order due to insufficient balance or positions.
        """
        if not user.can_place_order(side, symbol, quantity, cent_price):
            raise ValueError("User cannot place this order due to insufficient balance or positions.")
        
        order = cls(
            order_id=str(uuid.uuid4()),
            side=side,
            cent_price=cent_price,
            quantity=quantity,
            symbol=symbol,
            order_type=OrderType.LIMIT,
            timestamp=datetime.now(datetime.timezone.utc), # UTC timestamp to ensure consistency
            user=user
        )

        cls._log_order_creation(order)
        
        return order

    @staticmethod
    def _log_order_creation(order: 'Order'):
        """
        Logs order creation details for auditing purposes.
        
        Args:
            order: The order object being created.
        """
        print(f"Order Created: {order.order_id}, Type: {order.order_type}, Side: {order.side}, "
              f"Symbol: {order.symbol}, Quantity: {order.quantity}, Price (Cents): {order.cent_price}, "
              f"User: {order.user.username}, Timestamp: {order.timestamp}")