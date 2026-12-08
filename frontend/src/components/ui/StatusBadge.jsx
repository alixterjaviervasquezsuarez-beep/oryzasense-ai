import { theme } from '../../core/theme';

export function StatusBadge({ value, customLabel }) {
  const key = String(value || '').toUpperCase();
  const cfg = theme.statusBadgeMap[key] || {
    label: value || 'N/A',
    bg: 'bg-slate-100',
    text: 'text-slate-700',
    border: 'border-slate-200',
    dot: 'bg-slate-400',
  };

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold border ${cfg.bg} ${cfg.text} ${cfg.border}`}
    >
      <span className={`w-1.5 h-1.5 rounded-full ${cfg.dot}`} />
      {customLabel || cfg.label}
    </span>
  );
}

export default StatusBadge;
