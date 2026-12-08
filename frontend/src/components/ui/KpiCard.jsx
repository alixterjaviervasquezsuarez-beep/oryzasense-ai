export default function KpiCard({ title, value, subtitle, icon: Icon, trend, tone = 'forest' }) {
  const toneStyles = {
    forest: 'bg-forest-50 text-forest-700 border-forest-100',
    emerald: 'bg-emerald-50 text-emerald-700 border-emerald-100',
    amber: 'bg-amber-50 text-amber-700 border-amber-100',
    danger: 'bg-red-50 text-red-700 border-red-100',
    sky: 'bg-sky-50 text-sky-700 border-sky-100',
  };

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-card hover:shadow-soft transition-shadow">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">{title}</p>
          <p className="mt-2 text-2xl font-extrabold text-slate-900 tracking-tight">{value}</p>
        </div>
        {Icon && (
          <div className={`p-3 rounded-xl border ${toneStyles[tone] || toneStyles.forest}`}>
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>
      {(subtitle || trend) && (
        <div className="mt-3 flex items-center justify-between text-xs text-slate-500">
          <span>{subtitle}</span>
          {trend && <span className="font-semibold text-forest-700">{trend}</span>}
        </div>
      )}
    </div>
  );
}
