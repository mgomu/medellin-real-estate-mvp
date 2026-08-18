import { useState, useCallback } from 'react';
import { MapContainer, TileLayer, Marker, useMapEvents } from 'react-leaflet';
import L from 'leaflet';

// Fix default marker icon issue with Vite
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
});

// Medellín default center
const MEDELLIN_CENTER: [number, number] = [6.2442, -75.5812];

interface MapPickerProps {
  latitude?: number | null;
  longitude?: number | null;
  onChange: (lat: number, lng: number) => void;
}

function ClickHandler({ onSelect }: { onSelect: (lat: number, lng: number) => void }) {
  useMapEvents({
    click(e) {
      onSelect(e.latlng.lat, e.latlng.lng);
    },
  });
  return null;
}

export default function MapPicker({ latitude, longitude, onChange }: MapPickerProps) {
  const [pos, setPos] = useState<[number, number] | null>(
    latitude && longitude ? [latitude, longitude] : null
  );

  const handleClick = useCallback((lat: number, lng: number) => {
    setPos([lat, lng]);
    onChange(lat, lng);
  }, [onChange]);

  const center: [number, number] = pos || MEDELLIN_CENTER;

  return (
    <div>
      <label className="form-label">
        Ubicación en mapa (clic para colocar pin)
      </label>
      <MapContainer
        center={center}
        zoom={pos ? 15 : 12}
        style={{ height: 300, width: '100%', borderRadius: '0.5rem' }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <ClickHandler onSelect={handleClick} />
        {pos && <Marker position={pos} />}
      </MapContainer>
      {pos && (
        <p className="text-xs text-gray-500 mt-1">
          📍 Lat: {pos[0].toFixed(6)}, Lng: {pos[1].toFixed(6)}
        </p>
      )}
    </div>
  );
}
