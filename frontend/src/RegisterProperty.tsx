import { useState } from 'react';
import { createProperty, type PropertyCreate } from './api';
import { useUser } from './UserContext';
import { showToast } from './Toast';
import MapPicker from './MapPicker';

const PROPERTY_TYPES = ['vivienda', 'comercial', 'lote', 'oficina', 'industrial'];
const STATUSES = ['en_diseno', 'en_desarrollo', 'en_venta', 'vendido', 'apartado', 'inactivo'];
const STATUS_LABELS: Record<string, string> = {
  en_diseno: 'En Diseño',
  en_desarrollo: 'En Desarrollo',
  en_venta: 'En Venta',
  vendido: 'Vendido',
  apartado: 'Apartado',
  inactivo: 'Inactivo',
};
const TYPE_LABELS: Record<string, string> = {
  vivienda: 'Vivienda',
  comercial: 'Comercial',
  lote: 'Lote',
  oficina: 'Oficina',
  industrial: 'Industrial',
};

export default function RegisterProperty() {
  const { currentUser } = useUser();
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState<PropertyCreate>({
    name: '',
    property_type: 'vivienda',
    status: 'en_venta',
    developer: '',
    address_full: '',
    address_street: '',
    address_number: '',
    area_m2: undefined,
    rooms: undefined,
    bathrooms: undefined,
    parking: undefined,
    year_built: undefined,
    description: '',
  });
  const [lat, setLat] = useState<number | null>(null);
  const [lng, setLng] = useState<number | null>(null);

  const set = (field: string, value: any) => setForm(prev => ({ ...prev, [field]: value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.name.trim()) {
      showToast('El nombre es obligatorio', 'error');
      return;
    }
    setLoading(true);
    try {
      const payload: PropertyCreate = {
        ...form,
        ...(lat !== null && lng !== null ? { latitude: lat, longitude: lng } : {}),
      };
      // Remove empty optional strings
      Object.keys(payload).forEach(k => {
        const v = (payload as any)[k];
        if (v === '' || v === undefined) delete (payload as any)[k];
      });
      if (currentUser) (payload as any).created_by = currentUser.id;
      await createProperty(payload);
      showToast('Propiedad registrada exitosamente!');
      // Reset form
      setForm({
        name: '', property_type: 'vivienda', status: 'en_venta',
        developer: '', address_full: '', address_street: '', address_number: '',
        area_m2: undefined, rooms: undefined, bathrooms: undefined,
        parking: undefined, year_built: undefined, description: '',
      });
      setLat(null);
      setLng(null);
    } catch (err: any) {
      showToast(`Error: ${err.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h2 className="card-header">📋 Registrar Propiedad / Proyecto</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Row 1: Name + Type + Status */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="form-label">Nombre *</label>
            <input className="form-input" value={form.name} onChange={e => set('name', e.target.value)} placeholder="Ej: Torres del Parque" required />
          </div>
          <div>
            <label className="form-label">Tipo *</label>
            <select className="form-select" value={form.property_type} onChange={e => set('property_type', e.target.value)}>
              {PROPERTY_TYPES.map(t => <option key={t} value={t}>{TYPE_LABELS[t]}</option>)}
            </select>
          </div>
          <div>
            <label className="form-label">Estado *</label>
            <select className="form-select" value={form.status} onChange={e => set('status', e.target.value)}>
              {STATUSES.map(s => <option key={s} value={s}>{STATUS_LABELS[s]}</option>)}
            </select>
          </div>
        </div>

        {/* Row 2: Developer + Address */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="form-label">Desarrollador</label>
            <input className="form-input" value={form.developer || ''} onChange={e => set('developer', e.target.value)} placeholder="Ej: EPM Vivienda" />
          </div>
          <div>
            <label className="form-label">Dirección</label>
            <input className="form-input" value={form.address_full || ''} onChange={e => set('address_full', e.target.value)} placeholder="Dirección completa" />
          </div>
        </div>

        {/* Row 3: Street + Number */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="form-label">Calle</label>
            <input className="form-input" value={form.address_street || ''} onChange={e => set('address_street', e.target.value)} placeholder="Calle" />
          </div>
          <div>
            <label className="form-label">Número</label>
            <input className="form-input" value={form.address_number || ''} onChange={e => set('address_number', e.target.value)} placeholder="Nº" />
          </div>
        </div>

        {/* Row 4: Numeric fields */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <label className="form-label">Área m²</label>
            <input type="number" className="form-input" value={form.area_m2 || ''} onChange={e => set('area_m2', e.target.value ? Number(e.target.value) : undefined)} placeholder="m²" min="0" step="0.01" />
          </div>
          <div>
            <label className="form-label">Habitaciones</label>
            <input type="number" className="form-input" value={form.rooms || ''} onChange={e => set('rooms', e.target.value ? Number(e.target.value) : undefined)} placeholder="0" min="0" />
          </div>
          <div>
            <label className="form-label">Baños</label>
            <input type="number" className="form-input" value={form.bathrooms || ''} onChange={e => set('bathrooms', e.target.value ? Number(e.target.value) : undefined)} placeholder="0" min="0" />
          </div>
          <div>
            <label className="form-label">Parqueadero</label>
            <input type="number" className="form-input" value={form.parking || ''} onChange={e => set('parking', e.target.value ? Number(e.target.value) : undefined)} placeholder="0" min="0" />
          </div>
        </div>

        {/* Description */}
        <div>
          <label className="form-label">Descripción</label>
          <textarea className="form-input" rows={3} value={form.description || ''} onChange={e => set('description', e.target.value)} placeholder="Descripción de la propiedad..." />
        </div>

        {/* Map */}
        <MapPicker latitude={lat} longitude={lng} onChange={(la, lo) => { setLat(la); setLng(lo); }} />

        <div className="flex justify-end">
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Registrando...' : '🏢 Registrar Propiedad'}
          </button>
        </div>
      </form>
    </div>
  );
}
