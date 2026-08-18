import { useState, useEffect, createContext, useContext, type ReactNode } from 'react';
import type { User } from './api';
import { getUsers, createUser } from './api';

interface UserContextType {
  currentUser: User | null;
  loading: boolean;
  setCurrentUser: (user: User) => void;
  logout: () => void;
}

const UserContext = createContext<UserContextType>({
  currentUser: null,
  loading: true,
  setCurrentUser: () => {},
  logout: () => {},
});

export function UserProvider({ children }: { children: ReactNode }) {
  const [currentUser, setCurrentUserState] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const stored = localStorage.getItem('realestate_user');
    if (stored) {
      try {
        setCurrentUserState(JSON.parse(stored));
      } catch { /* ignore */ }
    }
    setLoading(false);
  }, []);

  const setCurrentUser = (user: User) => {
    setCurrentUserState(user);
    localStorage.setItem('realestate_user', JSON.stringify(user));
  };

  const logout = () => {
    setCurrentUserState(null);
    localStorage.removeItem('realestate_user');
  };

  return (
    <UserContext.Provider value={{ currentUser, loading, setCurrentUser, logout }}>
      {children}
    </UserContext.Provider>
  );
}

export function useUser() {
  return useContext(UserContext);
}

/**
 * Quick login: fetch users, find by name or create new.
 */
export async function quickLogin(name: string): Promise<User> {
  const users = await getUsers();
  let user = users.find(u =>
    u.full_name.toLowerCase() === name.toLowerCase() ||
    u.username.toLowerCase() === name.toLowerCase()
  );
  if (!user) {
    const username = name.toLowerCase().replace(/\s+/g, '.').replace(/[^a-z0-9.]/g, '');
    user = await createUser({
      username,
      full_name: name,
      role: 'agent',
    });
  }
  return user;
}
