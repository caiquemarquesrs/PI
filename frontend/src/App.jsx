import React, { useEffect, useState } from 'react';
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const WS_BASE_URL = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000';

function App() {
  const [cliente, setCliente] = useState('');
  const [peca, setPeca] = useState('');
  const [loading, setLoading] = useState(false);
  const [orders, setOrders] = useState([]);
  const [selectedOrder, setSelectedOrder] = useState(null);
  const [statusRealTime, setStatusRealTime] = useState(null);
  const [ws, setWs] = useState(null);

  const loadOrders = async () => {
    const res = await axios.get(`${API_BASE_URL}/orders`);
    setOrders(res.data);
  };

  useEffect(() => {
    loadOrders().catch(console.error);
  }, []);

  const handleCreateOrder = async (e) => {
    e.preventDefault();
    if (!cliente || !peca) return;
    setLoading(true);
    try {
      const res = await axios.post(`${API_BASE_URL}/orders`, { cliente, peca });
      setCliente('');
      setPeca('');
      await loadOrders();
      handleSelectOrder(res.data);
    } catch (err) {
      console.error(err);
      alert('Erro ao criar pedido');
    } finally {
      setLoading(false);
    }
  };

  const handleSelectOrder = (order) => {
    setSelectedOrder(order);
    setStatusRealTime(order.status);
    if (ws) {
      ws.close();
    }
    const socket = new WebSocket(`${WS_BASE_URL}/ws/orders/${order.id}`);
    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setStatusRealTime(data.status);
      setOrders((prev) =>
        prev.map((o) => (o.id === data.order_id ? { ...o, status: data.status } : o))
      );
    };
    socket.onerror = () => {
      console.error('Erro no WebSocket');
    };
    setWs(socket);
  };

  useEffect(() => {
    return () => {
      if (ws) {
        ws.close();
      }
    };
  }, [ws]);

  const getStatusColor = (status) => {
    switch (status) {
      case 'PROCESSANDO':
        return '#fbbf24';
      case 'ENVIADO':
        return '#3b82f6';
      case 'ENTREGUE':
        return '#22c55e';
      default:
        return '#9ca3af';
    }
  };

  return (
    <div className="app-container">
      <header className="header">
        <h1>AutoHub</h1>
        <p>Sistema de pedidos com processamento assíncrono e atualização em tempo real</p>
      </header>

      <main className="main-layout">
        <section className="card">
          <h2>Novo Pedido</h2>
          <form onSubmit={handleCreateOrder} className="form">
            <div className="form-group">
              <label>Cliente</label>
              <input
                type="text"
                value={cliente}
                onChange={(e) => setCliente(e.target.value)}
                placeholder="Nome do cliente"
              />
            </div>
            <div className="form-group">
              <label>Peça</label>
              <input
                type="text"
                value={peca}
                onChange={(e) => setPeca(e.target.value)}
                placeholder="Nome da peça"
              />
            </div>
            <button type="submit" disabled={loading}>
              {loading ? 'Enviando...' : 'Criar Pedido'}
            </button>
          </form>
        </section>

        <section className="card">
          <h2>Pedidos</h2>
          <button className="secondary-btn" onClick={loadOrders}>
            Atualizar lista
          </button>
          <ul className="orders-list">
            {orders.map((order) => (
              <li
                key={order.id}
                className={`order-item ${
                  selectedOrder && selectedOrder.id === order.id ? 'selected' : ''
                }`}
                onClick={() => handleSelectOrder(order)}
              >
                <div>
                  <strong>{order.cliente}</strong> - {order.peca}
                </div>
                <span
                  className="status-pill"
                  style={{ backgroundColor: getStatusColor(order.status) }}
                >
                  {order.status}
                </span>
              </li>
            ))}
          </ul>
        </section>

        <section className="card">
          <h2>Status do Pedido</h2>
          {selectedOrder ? (
            <div>
              <p>
                <strong>Cliente:</strong> {selectedOrder.cliente}
              </p>
              <p>
                <strong>Peça:</strong> {selectedOrder.peca}
              </p>
              <div className="timeline">
                {['PROCESSANDO', 'ENVIADO', 'ENTREGUE'].map((step) => (
                  <div key={step} className="timeline-step">
                    <div
                      className={`timeline-circle ${
                        statusRealTime === step ||
                        (step === 'ENVIADO' && statusRealTime === 'ENTREGUE')
                          ? 'active'
                          : ''
                      }`}
                    />
                    <span>{step}</span>
                  </div>
                ))}
              </div>
              <p className="current-status">
                Status atual: <strong>{statusRealTime}</strong>
              </p>
            </div>
          ) : (
            <p>Selecione um pedido para acompanhar o status em tempo real.</p>
          )}
        </section>
      </main>
    </div>
  );
}

export default App;

