import uuid
from datetime import datetime
from typing import List

from fastapi import Depends, FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .database import get_session, init_db
from .kafka_producer import kafka_producer_service
from .models import Order, OrderStatus
from .schemas import OrderCreate, OrderRead, OrderStatusUpdate
from .websocket_manager import order_ws_manager

app = FastAPI(title="AutoHub API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup() -> None:
    await init_db()
    await kafka_producer_service.start()


@app.on_event("shutdown")
async def on_shutdown() -> None:
    await kafka_producer_service.stop()


@app.post("/orders", response_model=OrderRead)
async def create_order(
    order_in: OrderCreate, session: AsyncSession = Depends(get_session)
) -> OrderRead:
    order = Order(cliente=order_in.cliente, peca=order_in.peca)
    session.add(order)
    await session.commit()
    await session.refresh(order)

    await kafka_producer_service.send_order_created(str(order.id))

    return OrderRead.from_orm(order)


@app.get("/orders", response_model=List[OrderRead])
async def list_orders(session: AsyncSession = Depends(get_session)) -> List[OrderRead]:
    result = await session.execute(select(Order).order_by(Order.created_at.desc()))
    orders = result.scalars().all()
    return [OrderRead.from_orm(o) for o in orders]


@app.get("/orders/{order_id}", response_model=OrderRead)
async def get_order(order_id: uuid.UUID, session: AsyncSession = Depends(get_session)) -> OrderRead:
    result = await session.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if order is None:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    return OrderRead.from_orm(order)


@app.put("/orders/{order_id}/status", response_model=OrderRead)
async def update_order_status(
    order_id: uuid.UUID,
    status_update: OrderStatusUpdate,
    session: AsyncSession = Depends(get_session),
) -> OrderRead:
    result = await session.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if order is None:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")

    order.status = status_update.status
    order.updated_at = datetime.utcnow()

    await session.commit()
    await session.refresh(order)

    await order_ws_manager.broadcast_status(str(order.id), order.status)

    return OrderRead.from_orm(order)


@app.websocket("/ws/orders/{order_id}")
async def order_status_ws(websocket: WebSocket, order_id: str) -> None:
    await order_ws_manager.connect(order_id, websocket)
    try:
        while True:
            # Mantém a conexão aberta; ignoramos mensagens do cliente.
            await websocket.receive_text()
    except WebSocketDisconnect:
        order_ws_manager.disconnect(order_id, websocket)

