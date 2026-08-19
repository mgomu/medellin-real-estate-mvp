import { useState, useEffect, useCallback, useRef } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMapEvents } from 'react-leaflet';
import L from 'leaflet';
import { getPropertiesInBBox, type Property } from './api';
import { showToast } from './Toast';

// Fix default marker icon issue with Vite
// eslint-disable-next-line @typescript-eslint/no-explicit-any
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
});

// Medellín default center
const MEDELLIN_CENTER: [number, number] = [6.2442, -75.5812];
const DEFAULT_ZOOM = 13;

const STATUSES = ['en_diseno', 'en_desarrollo', 'en_venta', 'vendido', 'apartado', 'inactivo'];
const STATUS_LABELS: Record<string, string> = {
  en_diseno: 'En Diseño', en_desarrollo: 'En Desarrollo', en_venta: 'En Venta',
  vendido: 'Vendido', apartado: 'Apartado', inactivo: 'Inactivo',
};
const TYPE_LABELS: Record<string, string> = {
  vivienda: 'Vivienda', comercial: 'Comercial', lote: 'Lote', oficina: 'Oficina', industrial: 'Industrial',
};

type Filters = {
  property_type: string;
  status: string;
};

function bboxFromMap(map: L.Map): Record<string, string> {
  const bounds = map.getBounds();
  return {
    south: bounds.getSouth().toFixed(6),
    north: bounds.getNorth().toFixed(6),
    west: bounds.getWest().toFixed(6),
    east: bounds.getEast().toFixed(6),
  };
}

function MapController({
  filters,
  onLoad,
  onBoundsChange,
}: {
  filters: Filters;
  onLoad: (props: Property[]) => void;
  onBoundsChange: (bounds: Record<string, string>) => void;
}) {
  const map = useMapEvents({
    moveend() {
      const bbox = bboxFromMap(map);
      onBoundsChange(bbox);
      load(bbox);
    },
    zoomend() {
      const bbox = bboxFromMap(map);
      onBoundsChange(bbox);
      load(bbox);
    },
  });

  const load = useCallback(
    async (bbox: Record<string, string>) => {
      try {
        const params: Record<string, string> = { ...bbox };
        if (filters.property_type) params.property_type = filters.property_type;
        if (filters.status) params.status = filters.status;
        const data = await getPropertiesInBBox(params);
        onLoad(data);
      } catch (err: any) {
        showToast(`Error cargando inmuebles: ${err.message}`, 'error');
        onLoad([]);
      }
    },
    [filters, onLoad]
  );

  useEffect(() => {
    const bbox = bboxFromMap(map);
    onBoundsChange(bbox);
    load(bbox);
  }, [filters, load, map, onBoundsChange]);

  return null;
}

function PropertyMarker({ property }: { property: Property }) {
  if (property.latitude == null || property.longitude == null) return null;

  const area = property.area_m2 != null ? `${property.area_m2} m²` : '—';

  return (
    <Marker position={[property.latitude, property.longitude]}>
      <Popup>
        <div className="space-y-1 text-sm">
          <p className="font-semibold text-gray-900">{property.name}</p>
          <p><span className="text-gray-500">Tipo:</span> {TYPE_LABELS[property.property_type] || property.property_type}</p>
          <p><span className="text-gray-500">Estado:</span> {STATUS_LABELS[property.status] || property.status}</p>
          <p><span className="text-gray-500">Dirección:</span> {property.address_full || '—'}</p>
          <p><span className="text-gray-500">Área:</span> {area}</p>
          <p><span className="text-gray-500">Desarrollador:</span> {property.developer || '—'}</p>
        </div>
      </Popup>
    </Marker>
  );
}

export default function PropertyMap() {
  const [filters, setFilters] = useState<Filters>({ property_type: '', status: '' });
  const [properties, setProperties] = useState<Property[]>([]);
  const [loading, setLoading] = useState(false);
  const [boundsLabel, setBoundsLabel] = useState<string>('');
  const [withCoordsCount, setWithCoordsCount] = useState(0);
  const [withoutCoordsCount, setWithoutCoordsCount] = useState(0);
  const mapRef = useRef<L.Map | null>(null);

  const handleLoad = useCallback((data: Property[]) => {
    setProperties(data);
    setWithCoordsCount(data.filter(p => p.latitude != null && p.longitude != null).length);
    setWithoutCoordsCount(data.filter(p => p.latitude == null || p.longitude == null).length);
    setLoading(false);
  }, []);

  const handleBoundsChange = useCallback((bbox: Record<string, string>) => {
    setBoundsLabel(`${bbox.south},${bbox.west} → ${bbox.north},${bbox.east}`);
  }, []);

  const setMap = useCallback((node: L.Map | null) => {
    if (node) mapRef.current = node;
  }, []);

  return (
    <div className="card h-[calc(100vh-180px)] min-h-[500px] flex flex-col">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3 mb-4">
        <div>
          <h2 className="card-header">🗺️ Mapa de Inmuebles</h2>
          <p className="text-xs text-gray-500 mt-1">
            {loading ? 'Cargando...' : `${withCoordsCount} marcadores visibles`}
            {withoutCoordsCount > 0 && ` · ${withoutCoordsCount} sin coordenadas`}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select
            className="form-select w-auto text-sm"
            value={filters.property_type}
            onChange={e => setFilters(f => ({ ...f, property_type: e.target.value }))}
          >
            <option value="">Todos los tipos</option>
            {Object.entries(TYPE_LABELS).map(([k, v]) => (
              <option key={k} value={k}>{v}</option>
            ))}
          </select>
          <select
            className="form-select w-auto text-sm"
            value={filters.status}
            onChange={e => setFilters(f => ({ ...f, status: e.target.value }))}
          >
            <option value="">Todos los estados</option>
            {STATUSES.map(s => (
              <option key={s} value={s}>{STATUS_LABELS[s]}</option>
            ))}
          </select>
          <button
            className="btn-secondary text-xs"
            onClick={() => {
              mapRef.current?.invalidateSize();
              const bbox = mapRef.current ? bboxFromMap(mapRef.current) : null;
              if (bbox) {
                setLoading(true);
                const params: Record<string, string> = { ...bbox };
                if (filters.property_type) params.property_type = filters.property_type;
                if (filters.status) params.status = filters.status;
                getPropertiesInBBox(params)
                  .then(handleLoad)
                  .catch((err: any) => {
                    showToast(`Error: ${err.message}`, 'error');
                    handleLoad([]);
                  });
              }
            }}
          >
            🔄 Actualizar
          </button>
        </div>
      </div>

      <div className="flex-1 relative rounded-xl overflow-hidden border border-gray-200">
        <MapContainer
          center={MEDELLIN_CENTER}
          zoom={DEFAULT_ZOOM}
          style={{ height: '100%', width: '100%' }}
          ref={setMap}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          <MapController
            filters={filters}
            onLoad={data => {
              setLoading(false);
              handleLoad(data);
            }}
            onBoundsChange={handleBoundsChange}
          />
          {properties.map(p => (
            <PropertyMarker key={p.id} property={p} />
          ))}
        </MapContainer>
      </div>

      {boundsLabel && (
        <p className="text-xs text-gray-400 mt-2">Área visible: {boundsLabel}</p>
      )}
    </div>
  );
}
