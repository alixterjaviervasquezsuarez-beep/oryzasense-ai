import { Columns, Eye, SlidersHorizontal, Sparkles } from 'lucide-react';
import { useState } from 'react';
import { resolveAssetUrl } from '../../core/api';
import StatusBadge from '../ui/StatusBadge';

export default function DiagnosisComparator({ inspection }) {
  const [viewMode, setViewMode] = useState('split'); // side | split
  const [sliderPos, setSliderPos] = useState(50);

  if (!inspection) return null;

  const image = inspection.images?.[0];
  const diagnosis = inspection.diagnoses?.[0];
  const origUrl = resolveAssetUrl(image?.original_url);
  const procUrl = resolveAssetUrl(image?.processed_url);

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-card space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-forest-600" />
            <h3 className="text-base font-bold text-slate-900">
              Visor Comparativo IA — {inspection.inspection_code}
            </h3>
          </div>
          <p className="text-xs text-slate-500 mt-0.5">
            Imagen Original vs Procesada con Bounding Box ({diagnosis?.ai_engine_mode?.toUpperCase() || 'DEMO'} · {diagnosis?.model_version})
          </p>
        </div>

        <div className="flex items-center gap-2 bg-slate-100 p-1 rounded-xl">
          <button
            type="button"
            onClick={() => setViewMode('split')}
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              viewMode === 'split' ? 'bg-white text-forest-900 shadow-sm' : 'text-slate-600'
            }`}
          >
            <SlidersHorizontal className="w-3.5 h-3.5" /> Deslizador
          </button>
          <button
            type="button"
            onClick={() => setViewMode('side')}
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              viewMode === 'side' ? 'bg-white text-forest-900 shadow-sm' : 'text-slate-600'
            }`}
          >
            <Columns className="w-3.5 h-3.5" /> Lado a Lado
          </button>
        </div>
      </div>

      {viewMode === 'side' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="rounded-xl overflow-hidden border border-slate-200 bg-forest-950">
            <div className="px-3 py-2 bg-forest-900 text-white text-xs font-semibold flex items-center gap-1.5">
              <Eye className="w-3.5 h-3.5 text-forest-300" /> Imagen Original Capturada
            </div>
            <img src={origUrl} alt="Hoja original" className="w-full h-72 object-contain bg-forest-950" />
          </div>
          <div className="rounded-xl overflow-hidden border border-forest-300 bg-forest-950">
            <div className="px-3 py-2 bg-forest-700 text-white text-xs font-semibold flex items-center justify-between">
              <span className="inline-flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5 text-amber-300" /> Procesada (Bounding Box IA)
              </span>
              <span>{diagnosis ? `${Math.round(diagnosis.confidence * 100)}% conf.` : ''}</span>
            </div>
            <img src={procUrl} alt="Hoja procesada con bounding boxes" className="w-full h-72 object-contain bg-forest-950" />
          </div>
        </div>
      ) : (
        <div className="space-y-3">
          <div className="relative w-full h-80 rounded-xl overflow-hidden border border-slate-200 bg-forest-950 select-none">
            <img
              src={procUrl}
              alt="Procesada IA"
              className="absolute inset-0 w-full h-full object-contain"
            />
            <div
              className="absolute inset-0 overflow-hidden"
              style={{ clipPath: `inset(0 ${100 - sliderPos}% 0 0)` }}
            >
              <img
                src={origUrl}
                alt="Original"
                className="w-full h-full object-contain"
              />
            </div>

            <div
              className="absolute top-0 bottom-0 w-0.5 bg-white shadow-[0_0_10px_rgba(0,0,0,0.6)] pointer-events-none"
              style={{ left: `${sliderPos}%` }}
            >
              <div className="absolute top-1/2 -translate-x-1/2 -translate-y-1/2 w-8 h-8 rounded-full bg-forest-700 border-2 border-white text-white flex items-center justify-center shadow-lg text-xs font-bold">
                ↔
              </div>
            </div>

            <span className="absolute top-3 left-3 px-2.5 py-1 rounded-md bg-black/65 text-white text-xs font-semibold">
              Original
            </span>
            <span className="absolute top-3 right-3 px-2.5 py-1 rounded-md bg-forest-700/90 text-white text-xs font-semibold">
              Procesada (Bounding Box)
            </span>
          </div>

          <div className="flex items-center gap-3">
            <span className="text-xs font-semibold text-slate-500">Original</span>
            <input
              type="range"
              min="0"
              max="100"
              value={sliderPos}
              onChange={(e) => setSliderPos(Number(e.target.value))}
              className="w-full accent-forest-700 cursor-pointer"
            />
            <span className="text-xs font-semibold text-forest-700">Bounding Box</span>
          </div>
        </div>
      )}

      {diagnosis && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 pt-2 border-t border-slate-100">
          <div className="lg:col-span-2 bg-forest-50/70 rounded-xl p-4 border border-forest-100 space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h4 className="font-bold text-forest-950 text-base">{diagnosis.detected_label}</h4>
              <div className="flex items-center gap-2">
                <StatusBadge value={diagnosis.category} />
                <StatusBadge value={diagnosis.severity} />
              </div>
            </div>
            <p className="text-sm text-slate-700 leading-relaxed">
              <span className="font-semibold text-forest-900">Recomendación agronómica: </span>
              {diagnosis.recommendations}
            </p>
          </div>

          <div className="bg-slate-50 rounded-xl p-4 border border-slate-200 space-y-2">
            <div className="flex justify-between text-xs">
              <span className="text-slate-500 font-medium">Confianza del modelo</span>
              <span className="font-bold text-forest-800">{Math.round(diagnosis.confidence * 100)}%</span>
            </div>
            <div className="w-full h-2 bg-slate-200 rounded-full overflow-hidden">
              <div
                className="h-full bg-forest-600 rounded-full"
                style={{ width: `${Math.round(diagnosis.confidence * 100)}%` }}
              />
            </div>
            <div className="flex justify-between text-xs pt-1">
              <span className="text-slate-500 font-medium">Área foliar afectada</span>
              <span className="font-bold text-slate-900">{diagnosis.affected_area_pct}%</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-slate-500 font-medium">Regiones detectadas</span>
              <span className="font-bold text-slate-900">{diagnosis.bounding_boxes?.length || 0} cajas</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
