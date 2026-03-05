import asyncio
import json
import os
from typing import Any, Dict

import httpx
from aiokafka import AIOKafkaConsumer


KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
ORDERS_TOPIC = os.getenv("KAFKA_ORDERS_TOPIC", "orders")
API_BASE_URL = os.getenv("API_BASE_URL", "http://backend:8000")


async def process_order_event(payload: Dict[str, Any]) -> None:
    order_id = payload.get("order_id")
    if not order_id:
        return

    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10.0) as client:
        try:
            await client.put(f"/orders/{order_id}/status", json={"status": "PROCESSANDO"})
            await asyncio.sleep(5)
            await client.put(f"/orders/{order_id}/status", json={"status": "ENVIADO"})
            await asyncio.sleep(5)
            await client.put(f"/orders/{order_id}/status", json={"status": "ENTREGUE"})
        except Exception as exc:
            print(f"Erro ao processar pedido {order_id}: {exc}", flush=True)


async def consume_orders() -> None:
    consumer = AIOKafkaConsumer(
        ORDERS_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        group_id="autohub-worker",
        enable_auto_commit=True,
    )
    await consumer.start()
    print("Worker Kafka iniciado e aguardando mensagens...", flush=True)
    try:
        async for msg in consumer:
            try:
                payload = json.loads(msg.value.decode("utf-8"))
            except Exception:
                print("Mensagem inválida recebida, ignorando.", flush=True)
                continue
            await process_order_event(payload)
    finally:
        await consumer.stop()


if __name__ == "__main__":
    asyncio.run(consume_orders())

