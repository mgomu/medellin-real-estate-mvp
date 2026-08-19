import { useState, useRef } from 'react';
import Papa from 'papaparse';
import { createProperty, type PropertyCreate } from './api';
import { showToast } from './Toast';

interface CsvRow {
  [key: string]: string;
}

interface ImportResult {
  total: number;
  success: number;
  errors: { row: number; message: string }[];
}

const TEMPLATE_HEADERS = [
  'name', 'property_type', 'status', 'developer', 'address_full',
  'address_street', 'address_number', 'area_m2', 'rooms', 'bathrooms',
  'parking', 'year_built', 'latitude', 'longitude', 'description',
];

export default function CsvImport() {
  const [file, setFile] = useState<File | null>(null);
  const [importing, setImporting] = useState(false);
  const [result, setResult] = useState<ImportResult | null>(null);
  const [preview, setPreview] = useState<CsvRow[]>([]);
  const fileRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (!f) return;
    setFile(f);
    setResult(null);

    Papa.parse(f, {
      header: true,
      skipEmptyLines: true,
      preview: 5,
      complete: (res) => setPreview(res.data as CsvRow[]),
    });
  };

  const downloadTemplate = () => {
    const csv = TEMPLATE_HEADERS.join(',') + '\n';
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'template_propiedades.csv';
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleImport = async () => {
    if (!file) return;
    setImporting(true);
    setResult(null);

    Papa.parse(file, {
      header: true,
      skipEmptyLines: true,
      complete: async (res) => {
        const rows = res.data as CsvRow[];
        const importResult: ImportResult = { total: rows.length, success: 0, errors: [] };

        for (let i = 0; i < rows.length; i++) {
          const row = rows[i];
          try {
            // Validate required fields
            if (!row.name?.trim()) {
              throw new Error('Campo "name" requerido');
            }
            if (!row.property_type?.trim()) {
              throw new Error('Campo "property_type" requerido');
            }

            const payload: PropertyCreate = {
              name: row.name.trim(),
              property_type: row.property_type.trim(),
              status: row.status?.trim() || 'en_venta',
              developer: row.developer?.trim() || undefined,
              address_full: row.address_full?.trim() || undefined,
              address_street: row.address_street?.trim() || undefined,
              address_number: row.address_number?.trim() || undefined,
              area_m2: row.area_m2 ? Number(row.area_m2) : undefined,
              rooms: row.rooms ? Number(row.rooms) : undefined,
              bathrooms: row.bathrooms ? Number(row.bathrooms) : undefined,
              parking: row.parking ? Number(row.parking) : undefined,
              year_built: row.year_built ? Number(row.year_built) : undefined,
              description: row.description?.trim() || undefined,
              latitude: row.latitude ? Number(row.latitude) : undefined,
              longitude: row.longitude ? Number(row.longitude) : undefined,
            };

            // Remove empty strings
            Object.keys(payload).forEach(k => {
              if ((payload as any)[k] === '' || (payload as any)[k] === undefined) {
                delete (payload as any)[k];
              }
            });

            await createProperty(payload);
            importResult.success++;
          } catch (err: any) {
            importResult.errors.push({ row: i + 2, message: err.message });
          }
        }

        setResult(importResult);
        setImporting(false);
        if (importResult.errors.length === 0) {
          showToast(`${importResult.success} propiedades importadas exitosamente!`);
        } else {
          showToast(`Importación completada: ${importResult.success}/${importResult.total} éxitos`, 'error');
        }
      },
    });
  };

  return (
    <div className="card">
      <h2 className="card-header">Importar propiedades desde CSV</h2>

      <div className="mb-4">
        <button className="btn-secondary text-xs" onClick={downloadTemplate}>
          ⬇️ Descargar plantilla CSV
        </button>
      </div>

      <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-primary-400 transition-colors">
        <input
          ref={fileRef}
          type="file"
          accept=".csv,.tsv,.txt"
          onChange={handleFileChange}
          className="hidden"
        />
        <p className="text-gray-500 mb-3">
          {file ? `📁 ${file.name}` : 'Arrastra un archivo CSV aquí o haz clic para seleccionar'}
        </p>
        <button className="btn-secondary" onClick={() => fileRef.current?.click()}>
          Seleccionar archivo
        </button>
      </div>

      {/* Preview */}
      {preview.length > 0 && (
        <div className="mt-4">
          <h3 className="text-sm font-medium text-gray-700 mb-2">Vista previa ({preview.length} filas mostradas):</h3>
          <div className="overflow-x-auto max-h-60 border rounded">
            <table className="text-xs">
              <thead>
                <tr className="bg-gray-50">
                  {Object.keys(preview[0]).map(h => (
                    <th key={h} className="px-2 py-1 text-left font-medium text-gray-600 border-b">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {preview.map((row, i) => (
                  <tr key={i} className="hover:bg-gray-50">
                    {Object.values(row).map((val, j) => (
                      <td key={j} className="px-2 py-1 border-b text-gray-700">{val || '—'}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="mt-4 flex gap-3">
            <button
              className="btn-primary"
              onClick={handleImport}
              disabled={importing}
            >
              {importing ? '⏳ Importando...' : `📥 Importar ${file ? '' : ''}propiedades`}
            </button>
            <button className="btn-secondary" onClick={() => { setFile(null); setPreview([]); setResult(null); }}>
              Cancelar
            </button>
          </div>
        </div>
      )}

      {/* Results */}
      {result && (
        <div className="mt-4 p-4 rounded-lg bg-gray-50">
          <h3 className="text-sm font-medium text-gray-700 mb-2">Resultado de importación:</h3>
          <div className="grid grid-cols-3 gap-4 text-center">
            <div>
              <div className="text-2xl font-bold text-gray-900">{result.total}</div>
              <div className="text-xs text-gray-500">Total filas</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-green-600">{result.success}</div>
              <div className="text-xs text-gray-500">Exitosas</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-red-600">{result.errors.length}</div>
              <div className="text-xs text-gray-500">Errores</div>
            </div>
          </div>
          {result.errors.length > 0 && (
            <div className="mt-3 max-h-40 overflow-y-auto">
              {result.errors.map((e, i) => (
                <div key={i} className="text-xs text-red-600 py-0.5">
                  Fila {e.row}: {e.message}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
