import { useState } from 'react';
import { useUser } from './UserContext';
import LoginForm from './LoginForm';
import RegisterProperty from './RegisterProperty';
import PriceObservationForm from './PriceObservationForm';
import TransactionForm from './TransactionForm';
import PropertyTable from './PropertyTable';
import PropertyMap from './PropertyMap';
import CsvImport from './CsvImport';
import Dashboard from './Dashboard';
import ToastContainer from './Toast';

type Tab = 'map' | 'overview' | 'register' | 'price' | 'transaction' | 'table' | 'import';

const NAV_ITEMS: { id: Tab; label: string; icon: string; section?: string }[] = [
  { id: 'map', label: 'Mapa', icon: 'M', section: 'Navegación' },
  { id: 'overview', label: 'Resumen', icon: 'R' },
  { id: 'table', label: 'Propiedades', icon: 'P' },
  { id: 'price', label: 'Precios', icon: '$' },
  { id: 'transaction', label: 'Transacciones', icon: 'T' },
  { id: 'import', label: 'Importar CSV', icon: '↑', section: 'Herramientas' },
];

export default function App() {
  const { currentUser, loading, logout } = useUser();
  const [activeTab, setActiveTab] = useState<Tab>('map');
  const navigate = (tab: string) => setActiveTab(tab as Tab);

  if (loading) return <div className="loading-screen"><span className="brand-mark">MR</span><span>Cargando…</span></div>;
  if (!currentUser) return <><LoginForm /><ToastContainer /></>;

  const pageTitle = NAV_ITEMS.find(item => item.id === activeTab)?.label || 'Mapa';
  const initials = currentUser.full_name.split(' ').map(part => part[0]).slice(0, 2).join('').toUpperCase();

  return (
    <div className="app-shell">
      <ToastContainer />
      <aside className="sidebar">
        <div className="brand"><div className="brand-mark">MR</div><div><strong>Medellín Real Estate</strong><span>Base inmobiliaria</span></div></div>
        <div className="workspace-switcher"><span className="workspace-dot" /><div><small>Base activa</small><b>Medellín</b></div></div>
        <nav className="sidebar-nav" aria-label="Navegación principal">
          {NAV_ITEMS.map(item => <div key={item.id}>{item.section && <p className="nav-section">{item.section}</p>}<button className={`nav-item ${activeTab === item.id ? 'active' : ''}`} onClick={() => setActiveTab(item.id)}><span className="nav-icon">{item.icon}</span><span>{item.label}</span></button></div>)}
        </nav>
        <div className="sidebar-bottom"><div className="help-card"><b>Ayuda</b><span>Consulta la guía de uso</span></div><button className="nav-item settings-item"><span className="nav-icon">·</span><span>Configuración</span></button></div>
      </aside>
      <div className="main-shell">
        <header className="topbar"><div className="mobile-brand"><div className="brand-mark">MR</div><strong>Medellín Real Estate</strong></div><div className="topbar-context"><span>Medellín</span><span>/</span><b>{pageTitle}</b></div><div className="topbar-actions"><button className="search-trigger"><span>Buscar</span><kbd>⌘ K</kbd></button><button className="top-icon" aria-label="Notificaciones">○</button><button className="profile-button" onClick={logout}><span className="avatar">{initials || 'MR'}</span><span className="profile-name">{currentUser.full_name}</span><span className="chevron">⌄</span></button></div></header>
        <main className="main-content">
          {activeTab === 'map' && <div className="section-page"><PageHeading eyebrow="Geografía" title="Mapa de inmuebles" description="Explora las propiedades visibles y filtra por tipo o estado." /><PropertyMap /></div>}
          {activeTab === 'overview' && <Dashboard onNavigate={navigate} />}
          {activeTab === 'register' && <div className="section-page"><PageHeading eyebrow="Propiedades" title="Registrar propiedad" description="Agrega una propiedad a la base." /><RegisterProperty /></div>}
          {activeTab === 'price' && <div className="section-page"><PageHeading eyebrow="Mercado" title="Precios" description="Registra observaciones y conserva su fuente." /><PriceObservationForm /></div>}
          {activeTab === 'transaction' && <div className="section-page"><PageHeading eyebrow="Mercado" title="Transacciones" description="Documenta operaciones inmobiliarias." /><TransactionForm /></div>}
          {activeTab === 'table' && <div className="section-page"><div className="page-heading compact"><div><p className="eyebrow">Inventario</p><h1>Propiedades</h1><p className="page-subtitle">Consulta y actualiza los registros.</p></div><button className="button button-primary" onClick={() => setActiveTab('register')}>Nueva propiedad</button></div><PropertyTable /></div>}
          {activeTab === 'import' && <div className="section-page"><PageHeading eyebrow="Herramientas" title="Importar CSV" description="Carga varias propiedades desde una plantilla." /><CsvImport /></div>}
        </main>
      </div>
    </div>
  );
}

function PageHeading({ eyebrow, title, description }: { eyebrow: string; title: string; description: string }) {
  return <div className="page-heading"><div><p className="eyebrow">{eyebrow}</p><h1>{title}</h1><p className="page-subtitle">{description}</p></div></div>;
}
