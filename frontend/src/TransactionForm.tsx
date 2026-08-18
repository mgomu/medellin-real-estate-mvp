import { useState, useEffect } from 'react';
import { getProperties, createTransaction, type Property } from './api';
import { useUser } from './UserContext';
import { showToast } from './Toast';

const TX_TYPES = ['venta', 'arriendo', 'cesion'];
const TX_LABELS: Record<string, string> = { venta: 'Venta', arriendo: 'Arriendo', cesion: 'Cesión' };

export default function TransactionForm() {
  const { currentUser } = useUser();
  const [properties, setProperties] = useState<Property[]>([]);
  const [loading, setLoading] = useState(false);
  const [loadingProps, setLoadingProps] = useState(true);
  const [form, setForm] = useState({
    property_id: '',
    transaction_type: 'venta',
    transaction_date: new Date().toISOString().split('T')[0],
    price_total: '',
    area_m2: '',
    currency: 'COP',
    buyer_name: '',
    seller_name: '',
    broker_name: '',
    notes: '',
  });

  useEffect(() => {
    getProperties({ limit: '200' }).then(p => { setProperties(p); setLoadingProps(false); }).catch(() => setLoadingProps(false));
  }, []);

  const set = (field: string, value: string) => setForm(prev => ({ ...prev, [field]: value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.property_id) { showToast('Selecciona una propiedad', 'error'); return; }
    if (!form.price_total || Number(form.price_total) <= 0) { showToast('Ingresa un precio total', 'error'); return; }
    if (!form.area_m2 || Number(form.area_m2) <= 0) { showToast('Ingresa el área', 'error'); return; }
    setLoading(true);
    try {
      const priceTotal = Number(form.price_total);
      const areaM2 = Number(form.area_m2);
      const payload: any = {
        property_id: form.property_id,
        transaction_type: form.transaction_type,
        transaction_date: form.transaction_date,
        price_total: priceTotal,
        area_m2: areaM2,
        price_per_m2: Math.round(priceTotal / areaM2),
        currency: form.currency,
        buyer_name: form.buyer_name || undefined,
        seller_name: form.seller_name || undefined,
        broker_name: form.broker_name || undefined,
        notes: form.notes || undefined,
      };
      if (currentUser) payload.created_by = currentUser.id;
      await createTransaction(payload);
      showToast('Transacción registrada exitosamente!');
      setForm({
        property_id: form.property_id, transaction_type: 'venta',
        transaction_date: new Date().toISOString().split('T')[0],
        price_total: '', area_m2: '', currency: 'COP',
        buyer_name: '', seller_name: '', broker_name: '', notes: '',
      });
    } catch (err: any) {
      showToast(`Error: ${err.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const selectedProp = properties.find(p => p.id === form.property_id);

  return (
    <div className="card">
      <h2 className="card-header">📝 Registrar Transacción</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="form-label">Propiedad *</label>
            {loadingProps ? (
              <div className="form-input text-gray-400">Cargando...</div>
            ) : (
              <select className="form-select" value={form.property_id} onChange={e => set('property_id', e.target.value)}>
                <option value="">-- Seleccionar --</option>
                {properties.map(p => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
            )}
          </div>
          <div>
            <label className="form-label">Tipo de transacción *</label>
            <select className="form-select" value={form.transaction_type} onChange={e => set('transaction_type', e.target.value)}>
              {TX_TYPES.map(t => <option key={t} value={t}>{TX_LABELS[t]}</option>)}
            </select>
          </div>
          <div>
            <label className="form-label">Fecha *</label>
            <input type="date" className="form-input" value={form.transaction_date} onChange={e => set('transaction_date', e.target.value)} required />
          </div>
        </div>

        {selectedProp && (
          <div className="bg-green-50 p-3 rounded-lg text-sm text-green-800">
            📍 {selectedProp.name} — {selectedProp.address_full || 'Sin dirección'}
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="form-label">Precio total *</label>
            <input type="number" className="form-input" value={form.price_total} onChange={e => set('price_total', e.target.value)} placeholder="Ej: 350000000" min="0" step="1" required />
          </div>
          <div>
            <label className="form-label">Área m² *</label>
            <input type="number" className="form-input" value={form.area_m2} onChange={e => set('area_m2', e.target.value)} placeholder="Ej: 85" min="0" step="0.01" required />
          </div>
          <div>
            <label className="form-label">Moneda *</label>
            <select className="form-select" value={form.currency} onChange={e => set('currency', e.target.value)}>
              <option value="COP">COP</option>
              <option value="USD">USD</option>
            </select>
          </div>
        </div>

        {form.price_total && form.area_m2 && (
          <div className="bg-gray-50 p-2 rounded text-sm text-gray-600">
            💵 Precio/m² calculado: {new Intl.NumberFormat('es-CO').format(Math.round(Number(form.price_total) / Number(form.area_m2)))} {form.currency}/m²
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="form-label">Comprador</label>
            <input className="form-input" value={form.buyer_name} onChange={e => set('buyer_name', e.target.value)} placeholder="Nombre del comprador" />
          </div>
          <div>
            <label className="form-label">Vendedor</label>
            <input className="form-input" value={form.seller_name} onChange={e => set('seller_name', e.target.value)} placeholder="Nombre del vendedor" />
          </div>
          <div>
            <label className="form-label">Corredor</label>
            <input className="form-input" value={form.broker_name} onChange={e => set('broker_name', e.target.value)} placeholder="Nombre del corredor" />
          </div>
        </div>

        <div>
          <label className="form-label">Notas</label>
          <textarea className="form-input" rows={2} value={form.notes} onChange={e => set('notes', e.target.value)} placeholder="Notas adicionales..." />
        </div>

        <div className="flex justify-end">
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Guardando...' : '📝 Registrar Transacción'}
          </button>
        </div>
      </form>
    </div>
  );
}
