/**
 * API client for the Medellín Real Estate backend.
 */

const API_BASE = import.meta.env.VITE_API_URL || '';

// ── Types ───────────────────────────────────────────────────────────

export interface Property {
  id: string;
  name: string;
  property_type: string;
  status: string;
  developer: string | null;
  address_full: string | null;
  address_street: string | null;
  address_number: string | null;
  neighborhood_id: string | null;
  area_m2: number | null;
  rooms: number | null;
  bathrooms: number | null;
  parking: number | null;
  year_built: number | null;
  description: string | null;
  created_by: string | null;
  created_at: string;
  updated_at: string;
  latitude: number | null;
  longitude: number | null;
}

export interface PropertyCreate {
  name: string;
  property_type: string;
  status: string;
  developer?: string;
  address_full?: string;
  address_street?: string;
  address_number?: string;
  neighborhood_id?: string;
  area_m2?: number;
  rooms?: number;
  bathrooms?: number;
  parking?: number;
  year_built?: number;
  description?: string;
  latitude?: number;
  longitude?: number;
}

export interface PriceObservation {
  id: string;
  property_id: string;
  price_per_m2: number;
  currency: string;
  property_type: string;
  source: string;
  source_url: string | null;
  notes: string | null;
  observed_date: string;
  created_by: string | null;
  created_at: string;
}

export interface PriceObservationCreate {
  property_id: string;
  price_per_m2: number;
  currency: string;
  property_type: string;
  source: string;
  source_url?: string;
  notes?: string;
  observed_date: string;
  created_by?: string;
}

export interface Transaction {
  id: string;
  property_id: string;
  transaction_type: string;
  transaction_date: string;
  price_total: number;
  price_per_m2: number | null;
  currency: string;
  area_m2: number;
  buyer_name: string | null;
  buyer_id_doc: string | null;
  seller_name: string | null;
  seller_id_doc: string | null;
  broker_name: string | null;
  notes: string | null;
  created_by: string | null;
  created_at: string;
}

export interface TransactionCreate {
  property_id: string;
  transaction_type: string;
  transaction_date: string;
  price_total: number;
  price_per_m2?: number;
  currency: string;
  area_m2: number;
  buyer_name?: string;
  buyer_id_doc?: string;
  seller_name?: string;
  seller_id_doc?: string;
  broker_name?: string;
  notes?: string;
  created_by?: string;
}

export interface User {
  id: string;
  username: string;
  full_name: string;
  email: string | null;
  role: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

// ── API calls ───────────────────────────────────────────────────────

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail || `API error ${res.status}`);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

// Users
export const getUsers = () => apiFetch<User[]>('/users/');
export const createUser = (data: { username: string; full_name: string; email?: string; role?: string }) =>
  apiFetch<User>('/users/', { method: 'POST', body: JSON.stringify(data) });

// Properties
export const getProperties = (params?: Record<string, string>) => {
  const qs = params ? '?' + new URLSearchParams(params).toString() : '';
  return apiFetch<Property[]>(`/properties/${qs}`);
};
export const getPropertiesInBBox = (params: Record<string, string>) => {
  const qs = '?' + new URLSearchParams(params).toString();
  return apiFetch<Property[]>(`/properties/bbox${qs}`);
};
export const getProperty = (id: string) => apiFetch<Property>(`/properties/${id}`);
export const createProperty = (data: PropertyCreate) =>
  apiFetch<Property>('/properties/', { method: 'POST', body: JSON.stringify(data) });
export const updateProperty = (id: string, data: Partial<PropertyCreate>) =>
  apiFetch<Property>(`/properties/${id}`, { method: 'PUT', body: JSON.stringify(data) });
export const deleteProperty = (id: string) =>
  apiFetch<void>(`/properties/${id}`, { method: 'DELETE' });

// Price Observations
export const getPropertyPrices = (propertyId: string) =>
  apiFetch<PriceObservation[]>(`/properties/${propertyId}/prices`);
export const createPriceObservation = (propertyId: string, data: Omit<PriceObservationCreate, 'property_id'>) =>
  apiFetch<PriceObservation>(`/properties/${propertyId}/prices`, { method: 'POST', body: JSON.stringify({ ...data, property_id: propertyId }) });

// Transactions
export const getTransactions = (params?: Record<string, string>) => {
  const qs = params ? '?' + new URLSearchParams(params).toString() : '';
  return apiFetch<Transaction[]>(`/transactions/${qs}`);
};
export const createTransaction = (data: TransactionCreate) =>
  apiFetch<Transaction>('/transactions/', { method: 'POST', body: JSON.stringify(data) });

// Analytics
export const getMarketSummary = () =>
  apiFetch<{ total_properties: number; total_price_observations: number; overall_avg_price_per_m2: number }>('/analytics/market-summary');
export const getAvgPriceByNeighborhood = (params?: Record<string, string>) => {
  const qs = params ? '?' + new URLSearchParams(params).toString() : '';
  return apiFetch<any[]>(`/analytics/avg-price-by-neighborhood${qs}`);
};
