export function SourceBadge({ source }) {
  const styles = {
    WOKWI: {
      label: "Simulado · Wokwi",
      classes: "bg-amber-100 text-amber-800 border-amber-200",
    },
    RASPBERRY_PI: {
      label: "Hardware Real · RPi",
      classes: "bg-emerald-100 text-emerald-800 border-emerald-200",
    },
    AI_DEMO: {
      label: "IA Demo (YOLO / CNN)",
      classes: "bg-sky-100 text-sky-800 border-sky-200",
    },
  };

  const current = styles[source] || styles.WOKWI;

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium border ${current.classes}`}
    >
      <span className="w-1.5 h-1.5 rounded-full bg-current" />
      {current.label}
    </span>
  );
}