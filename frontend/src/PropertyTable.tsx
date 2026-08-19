import { useState, useEffect, useCallback } from 'react';
import { getProperties, updateProperty, deleteProperty, type Property } from './api';
import { showToast } from './Toast';

const STATUSES = ['en_diseno', 'en_desarrollo', 'en_venta', 'vendido', 'apartado', 'inactivo'];
const STATUS_LABELS: Record<string, string> = {
  en_diseno: 'En Diseño', en_desarrollo: 'En Desarrollo', en_venta: 'En Venta',
  vendido: 'Vendido', apartado: 'Apartado', inactivo: 'Inactivo',
};
const TYPE_LABELS: Record<string, string> = {
  vivienda: 'Vivienda', comercial: 'Comercial', lote: 'Lote', oficina: 'Oficina', industrial: 'Industrial',
};

export default function PropertyTable() {
  const [properties, setProperties] = useState<Property[]>([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({ property_type: '', status: '' });
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editStatus, setEditStatus] = useState('');
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, string> = {};
      if (filters.property_type) params.property_type = filters.property_type;
      if (filters.status) params.status = filters.status;
      const data = await getProperties(params);
      setProperties(data);
    } catch (err: any) {
      showToast(`Error: ${err.message}`, 'error');
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => { load(); }, [load]);

  const handleStatusSave = async (id: string) => {
    try {
      await updateProperty(id, { status: editStatus });
      showToast('Estado actualizado');
      setEditingId(null);
      load();
    } catch (err: any) {
      showToast(`Error: ${err.message}`, 'error');
    }
  };

  const handleDelete = async (id: string, name: string) => {
    if (!confirm(`¿Eliminar "${name}"?`)) return;
    setDeletingId(id);
    try {
      await deleteProperty(id);
      showToast('Propiedad eliminada');
      load();
    } catch (err: any) {
      showToast(`Error: ${err.message}`, 'error');
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <div className="card">
      <h2 className="card-header">Inventario registrado</h2>

      {/* Filters */}
      <div className="flex flex-wrap gap-3 mb-4">
        <select className="form-select w-auto" value={filters.property_type} onChange={e => setFilters(f => ({ ...f, property_type: e.target.value }))}>
          <option value="">Todos los tipos</option>
          {Object.entries(TYPE_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select>
        <select className="form-select w-auto" value={filters.status} onChange={e => setFilters(f => ({ ...f, status: e.target.value }))}>
          <option value="">Todos los estados</option>
          {STATUSES.map(s => <option key={s} value={s}>{STATUS_LABELS[s]}</option>)}
        </select>
        <button className="btn-secondary text-xs" onClick={load}>🔄 Actualizar</button>
        <span className="text-sm text-gray-500 self-center">{properties.length} propiedades</span>
      </div>

      {/* Table */}
      {loading ? (
        <div className="text-center py-8 text-gray-400">Cargando propiedades...</div>
      ) : properties.length === 0 ? (
        <div className="text-center py-8 text-gray-400">No hay propiedades registradas</div>
      ) : (
        <div className="overflow-x-auto">
          <table className="data-table">
            <thead>
              <tr>
                <th>Nombre</th>
                <th>Tipo</th>
                <th>Estado</th>
                <th>Desarrollador</th>
                <th>Dirección</th>
                <th>Área</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {properties.map(p => (
                <tr key={p.id}>
                  <td className="font-medium">{p.name}</td>
                  <td>{TYPE_LABELS[p.property_type] || p.property_type}</td>
                  <td>
                    {editingId === p.id ? (
                      <div className="flex gap-1">
                        <select className="form-select text-xs py-1" value={editStatus} onChange={e => setEditStatus(e.target.value)}>
                          {STATUSES.map(s => <option key={s} value={s}>{STATUS_LABELS[s]}</option>)}
                        </select>
                        <button className="text-green-600 text-xs font-bold" onClick={() => handleStatusSave(p.id)}>✓</button>
                        <button className="text-gray-400 text-xs" onClick={() => setEditingId(null)}>✗</button>
                      </div>
                    ) : (
                      <span
                        className={`status-badge status-${p.status} cursor-pointer`}
                        onClick={() => { setEditingId(p.id); setEditStatus(p.status); }}
                        title="Click para cambiar estado"
                      >
                        {STATUS_LABELS[p.status] || p.status}
                      </span>
                    )}
                  </td>
                  <td className="text-sm text-gray-600">{p.developer || '—'}</td>
                  <td className="text-sm text-gray-600 max-w-[200px] truncate" title={p.address_full || ''}>{p.address_full || '—'}</td>
                  <td className="text-sm text-gray-600">{p.area_m2 ? `${p.area_m2} m²` : '—'}</td>
                  <td>
                    <div className="flex gap-2">
                      <button
                        type="button"
                        className="delete-button"
                        aria-label={`Eliminar ${p.name}`}
                        title={`Eliminar ${p.name}`}
                        onClick={() => handleDelete(p.id, p.name)}
                        disabled={deletingId === p.id}
                      >
                        {deletingId === p.id ? 'Eliminando…' : '🗑️ Eliminar'}
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
