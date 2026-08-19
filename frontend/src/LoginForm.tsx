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
    try { const user = await quickLogin(name.trim()); setCurrentUser(user); showToast(`Bienvenido, ${user.full_name}!`); }
    catch (err: any) { showToast(`Error: ${err.message}`, 'error'); }
    finally { setLoading(false); }
  };

  return <div className="login-shell"><div className="login-panel"><div className="login-card"><div className="brand login-brand"><div className="brand-mark">MR</div><div><strong>Medellín Real Estate</strong><span>Base inmobiliaria</span></div></div><div className="login-rule" /><p className="eyebrow">Acceso</p><h1>Entrar a la base</h1><p className="login-subtitle">Ingresa tu nombre para continuar.</p><form onSubmit={handleSubmit}><label className="form-label" htmlFor="full-name">Nombre completo</label><input id="full-name" type="text" className="form-input" placeholder="Ej. Ana Rodríguez" value={name} onChange={e => setName(e.target.value)} autoFocus required /><button type="submit" className="button button-primary button-large" disabled={loading}>{loading ? 'Entrando…' : 'Entrar'}<span>→</span></button></form><p className="login-note">La sesión se guarda en este dispositivo.</p></div><footer className="login-footer"><span>Medellín Real Estate</span><span>Uso interno</span></footer></div><div className="login-aside"><div className="aside-number">01</div><p>Una base sencilla para registrar propiedades, precios y transacciones del mercado de Medellín.</p></div></div>;
}
