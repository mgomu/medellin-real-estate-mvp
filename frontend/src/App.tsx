import { useState } from 'react';
import { useUser } from './UserContext';
import LoginForm from './LoginForm';
import RegisterProperty from './RegisterProperty';
import PriceObservationForm from './PriceObservationForm';
import TransactionForm from './TransactionForm';
import PropertyTable from './PropertyTable';
import PropertyMap from './PropertyMap';
import CsvImport from './CsvImport';
import ToastContainer from './Toast';

type Tab = 'map' | 'register' | 'price' | 'transaction' | 'table' | 'import';

const TABS: { id: Tab; label: string; icon: string }[] = [
  { id: 'map', label: 'Mapa', icon: '🗺️' },
  { id: 'register', label: 'Registrar Propiedad', icon: '🏢' },
  { id: 'price', label: 'Observar Precio', icon: '💰' },
  { id: 'transaction', label: 'Transacción', icon: '📝' },
  { id: 'table', label: 'Lista de Propiedades', icon: '📊' },
  { id: 'import', label: 'Importar CSV', icon: '📄' },
];

export default function App() {
  const { currentUser, loading, logout } = useUser();
  const [activeTab, setActiveTab] = useState<Tab>('map');

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-gray-400">Cargando...</div>
      </div>
    );
  }

  if (!currentUser) {
    return (
      <>
        <LoginForm />
        <ToastContainer />
      </>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <ToastContainer />

      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <h1 className="text-lg font-bold text-gray-900">🏢 Inmobiliaria Medellín</h1>
            <span className="text-xs text-gray-400 hidden md:inline">Base de conocimiento georreferenciada</span>
          </div>
          <div className="flex items-center gap-3">
            <span className="text-sm text-gray-600">
              👤 {currentUser.full_name}
            </span>
            <button className="text-xs text-gray-400 hover:text-gray-600" onClick={logout}>
              Salir
            </button>
          </div>
        </div>
      </header>

      {/* Tab Navigation */}
      <nav className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4">
          <div className="flex gap-1 overflow-x-auto py-2">
            {TABS.map(tab => (
              <button
                key={tab.id}
                className={`px-4 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-colors ${
                  activeTab === tab.id
                    ? 'bg-primary-100 text-primary-700'
                    : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100'
                }`}
                onClick={() => setActiveTab(tab.id)}
              >
                {tab.icon} {tab.label}
              </button>
            ))}
          </div>
        </div>
      </nav>

      {/* Content */}
      <main className="max-w-7xl mx-auto px-4 py-6">
        {activeTab === 'map' && <PropertyMap />}
        {activeTab === 'register' && <RegisterProperty />}
        {activeTab === 'price' && <PriceObservationForm />}
        {activeTab === 'transaction' && <TransactionForm />}
        {activeTab === 'table' && <PropertyTable />}
        {activeTab === 'import' && <CsvImport />}
      </main>
    </div>
  );
}
