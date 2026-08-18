import { useState } from 'react';
import { useUser, quickLogin } from './UserContext';
import { showToast } from './Toast';

export default function LoginForm() {
  const { setCurrentUser } = useUser();
  const [name, setName] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;
    setLoading(true);
    try {
      const user = await quickLogin(name.trim());
      setCurrentUser(user);
      showToast(`Bienvenido, ${user.full_name}!`);
    } catch (err: any) {
      showToast(`Error: ${err.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-green-50">
      <div className="card max-w-md w-full mx-4">
        <div className="text-center mb-6">
          <h1 className="text-2xl font-bold text-gray-900">🏢 Inmobiliaria Medellín</h1>
          <p className="text-gray-500 mt-2">Base de conocimiento inmobiliario georreferenciada</p>
        </div>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="form-label">Tu nombre</label>
            <input
              type="text"
              className="form-input"
              placeholder="Nombre completo"
              value={name}
              onChange={e => setName(e.target.value)}
              autoFocus
              required
            />
            <p className="text-xs text-gray-400 mt-1">
              Se creará un usuario automáticamente si no existe
            </p>
          </div>
          <button
            type="submit"
            className="btn-primary w-full"
            disabled={loading}
          >
            {loading ? 'Entrando...' : 'Entrar'}
          </button>
        </form>
      </div>
    </div>
  );
}
