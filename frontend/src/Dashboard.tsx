import { useEffect, useState } from 'react';
import { getMarketSummary, getProperties, getTransactions, type Property, type Transaction } from './api';

interface DashboardProps { onNavigate: (tab: string) => void; }

const STATUS_LABELS: Record<string, string> = { en_diseno: 'En diseño', en_desarrollo: 'En desarrollo', en_venta: 'En venta', vendido: 'Vendido', apartado: 'Apartado', inactivo: 'Inactivo' };
const TYPE_LABELS: Record<string, string> = { vivienda: 'Vivienda', comercial: 'Comercial', lote: 'Lote', oficina: 'Oficina', industrial: 'Industrial' };

function formatMoney(value: number | null | undefined) {
  if (value == null) return '—';
  return new Intl.NumberFormat('es-CO', { notation: 'compact', maximumFractionDigits: 1 }).format(value);
}

function formatDate(value?: string) {
  if (!value) return '—';
  return new Intl.DateTimeFormat('es-CO', { day: '2-digit', month: 'short' }).format(new Date(value));
}

export default function Dashboard({ onNavigate }: DashboardProps) {
  const [summary, setSummary] = useState<{ total_properties: number; total_price_observations: number; overall_avg_price_per_m2: number } | null>(null);
  const [properties, setProperties] = useState<Property[]>([]);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getMarketSummary().catch(() => null), getProperties({ limit: '200' }).catch(() => []), getTransactions().catch(() => [])]).then(([market, props, txs]) => {
      setSummary(market); setProperties(props); setTransactions(txs); setLoading(false);
    });
  }, []);

  const activeCount = properties.filter(p => ['en_venta', 'en_desarrollo'].includes(p.status)).length;
  const mappedCount = properties.filter(p => p.latitude != null && p.longitude != null).length;
  const typeCounts = Object.entries(properties.reduce<Record<string, number>>((acc, p) => { acc[p.property_type] = (acc[p.property_type] || 0) + 1; return acc; }, {})).sort((a, b) => b[1] - a[1]).slice(0, 4);

  return <div className="dashboard-page">
    <div className="page-heading"><div><p className="eyebrow">Resumen</p><h1>Estado de la base</h1><p className="page-subtitle">Una vista rápida de los registros de Medellín.</p></div><button className="button button-primary" onClick={() => onNavigate('register')}>Nueva propiedad</button></div>

    <section className="metric-grid" aria-label="Indicadores">
      <Metric label="Propiedades" value={loading ? '…' : (summary?.total_properties ?? properties.length)} note={`${activeCount} activas`} />
      <Metric label="Precio promedio / m²" value={formatMoney(summary?.overall_avg_price_per_m2)} note="COP" />
      <Metric label="Observaciones de precio" value={loading ? '…' : (summary?.total_price_observations ?? '—')} note="Total registrado" />
      <Metric label="Transacciones" value={loading ? '…' : transactions.length} note="Total registrado" />
    </section>

    <section className="dashboard-columns">
      <article className="panel activity-panel"><div className="panel-header"><div><h2>Propiedades recientes</h2><p>Últimos registros modificados</p></div><button className="text-button" onClick={() => onNavigate('table')}>Ver todas →</button></div>
        {properties.length === 0 && !loading ? <div className="empty-state">Aún no hay propiedades registradas.</div> : <div className="activity-list">{properties.slice(0, 7).map(property => <div className="activity-row" key={property.id}><div className="activity-main"><strong>{property.name}</strong><span>{TYPE_LABELS[property.property_type] || property.property_type} · {property.address_full || 'Sin dirección'}</span></div><span className={`status-chip status-${property.status}`}>{STATUS_LABELS[property.status] || property.status}</span><time>{formatDate(property.updated_at || property.created_at)}</time></div>)}</div>}
      </article>
      <article className="panel"><div className="panel-header"><div><h2>Distribución</h2><p>Propiedades por tipo</p></div></div>{typeCounts.length === 0 ? <div className="empty-state">Sin datos todavía.</div> : <div className="type-bars">{typeCounts.map(([type, count]) => <div className="type-bar" key={type}><div><span>{TYPE_LABELS[type] || type}</span><b>{count}</b></div><div className="bar-track"><span style={{ width: `${Math.max(12, (count / typeCounts[0][1]) * 100)}%` }} /></div></div>)}</div>}<div className="coverage-note"><b>{mappedCount}</b> con ubicación en el mapa</div></article>
    </section>

    <section className="dashboard-columns secondary"><article className="panel simple-insight"><h2>Datos de mercado</h2><p>El precio promedio se calcula con las observaciones disponibles en la base.</p><div className="insight-value">{formatMoney(summary?.overall_avg_price_per_m2)} <small>COP / m²</small></div><button className="text-button" onClick={() => onNavigate('price')}>Registrar observación →</button></article><article className="panel simple-insight"><h2>Acciones habituales</h2><div className="quick-actions"><button onClick={() => onNavigate('register')}>Registrar propiedad <span>→</span></button><button onClick={() => onNavigate('price')}>Observar un precio <span>→</span></button><button onClick={() => onNavigate('import')}>Importar un CSV <span>→</span></button></div></article></section>
  </div>;
}

function Metric({ label, value, note }: { label: string; value: string | number; note: string }) {
  return <article className="metric-card"><span className="metric-label">{label}</span><strong>{value}</strong><small>{note}</small></article>;
}
