import { useState, useEffect } from 'react';
import { getProperties, createPriceObservation, type Property } from './api';
import { useUser } from './UserContext';
import { showToast } from './Toast';

const PROPERTY_TYPES = ['vivienda', 'comercial', 'lote', 'oficina', 'industrial'];
const TYPE_LABELS: Record<string, string> = {
  vivienda: 'Vivienda', comercial: 'Comercial', lote: 'Lote', oficina: 'Oficina', industrial: 'Industrial',
};
const SOURCES = ['manual', 'agent', 'web_scrape', 'official'];
const SOURCE_LABELS: Record<string, string> = {
  manual: 'Manual', agent: 'Agente', web_scrape: 'Web Scrape', official: 'Oficial',
};

export default function PriceObservationForm() {
  const { currentUser } = useUser();
  const [properties, setProperties] = useState<Property[]>([]);
  const [loading, setLoading] = useState(false);
  const [loadingProps, setLoadingProps] = useState(true);
  const [form, setForm] = useState({
    property_id: '',
    price_per_m2: '',
    currency: 'COP',
    property_type: 'vivienda',
    source: 'manual',
    source_url: '',
    notes: '',
    observed_date: new Date().toISOString().split('T')[0],
  });

  useEffect(() => {
    getProperties({ limit: '200' }).then(p => {
      setProperties(p);
      setLoadingProps(false);
    }).catch(() => setLoadingProps(false));
  }, []);

  const set = (field: string, value: string) => setForm(prev => ({ ...prev, [field]: value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.property_id) { showToast('Selecciona una propiedad', 'error'); return; }
    if (!form.price_per_m2 || Number(form.price_per_m2) <= 0) { showToast('Ingresa un precio válido', 'error'); return; }
    setLoading(true);
    try {
      const payload: any = {
        price_per_m2: Number(form.price_per_m2),
        currency: form.currency,
        property_type: form.property_type,
        source: form.source,
        source_url: form.source_url || undefined,
        notes: form.notes || undefined,
        observed_date: form.observed_date,
      };
      if (currentUser) payload.created_by = currentUser.id;
      await createPriceObservation(form.property_id, payload);
      showToast('Observación de precio registrada!');
      setForm(prev => ({ ...prev, price_per_m2: '', source_url: '', notes: '' }));
    } catch (err: any) {
      showToast(`Error: ${err.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const selectedProp = properties.find(p => p.id === form.property_id);

  return (
    <div className="card">
      <h2 className="card-header">💰 Registrar Observación de Precio/m²</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="form-label">Propiedad *</label>
            {loadingProps ? (
              <div className="form-input text-gray-400">Cargando propiedades...</div>
            ) : (
              <select className="form-select" value={form.property_id} onChange={e => set('property_id', e.target.value)}>
                <option value="">-- Seleccionar propiedad --</option>
                {properties.map(p => (
                  <option key={p.id} value={p.id}>{p.name} ({TYPE_LABELS[p.property_type] || p.property_type})</option>
                ))}
              </select>
            )}
          </div>
          <div>
            <label className="form-label">Tipo de inmueble *</label>
            <select className="form-select" value={form.property_type} onChange={e => set('property_type', e.target.value)}>
              {PROPERTY_TYPES.map(t => <option key={t} value={t}>{TYPE_LABELS[t]}</option>)}
            </select>
          </div>
        </div>

        {selectedProp && (
          <div className="bg-blue-50 p-3 rounded-lg text-sm text-blue-800">
            📍 {selectedProp.name} — {selectedProp.address_full || 'Sin dirección'} — Estado: {selectedProp.status}
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="form-label">Precio/m² *</label>
            <input type="number" className="form-input" value={form.price_per_m2} onChange={e => set('price_per_m2', e.target.value)} placeholder="Ej: 3500000" min="0" step="1" required />
          </div>
          <div>
            <label className="form-label">Moneda *</label>
            <select className="form-select" value={form.currency} onChange={e => set('currency', e.target.value)}>
              <option value="COP">COP</option>
              <option value="USD">USD</option>
            </select>
          </div>
          <div>
            <label className="form-label">Fuente *</label>
            <select className="form-select" value={form.source} onChange={e => set('source', e.target.value)}>
              {SOURCES.map(s => <option key={s} value={s}>{SOURCE_LABELS[s]}</option>)}
            </select>
          </div>
          <div>
            <label className="form-label">Fecha *</label>
            <input type="date" className="form-input" value={form.observed_date} onChange={e => set('observed_date', e.target.value)} required />
          </div>
        </div>

        <div>
          <label className="form-label">URL de fuente (opcional)</label>
          <input className="form-input" value={form.source_url} onChange={e => set('source_url', e.target.value)} placeholder="https://..." />
        </div>

        <div>
          <label className="form-label">Notas</label>
          <textarea className="form-input" rows={2} value={form.notes} onChange={e => set('notes', e.target.value)} placeholder="Observaciones adicionales..." />
        </div>

        <div className="flex justify-end">
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Guardando...' : '💰 Registrar Precio'}
          </button>
        </div>
      </form>
    </div>
  );
}
