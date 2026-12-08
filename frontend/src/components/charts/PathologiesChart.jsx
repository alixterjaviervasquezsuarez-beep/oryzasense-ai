import {
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
} from 'recharts';
import { theme } from '../../core/theme';

export default function PathologiesChart({ data = [] }) {
  const hasData = data.length > 0;

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-card">
      <div className="mb-4">
        <h3 className="text-base font-bold text-slate-900">Distribución de Patologías IA</h3>
        <p className="text-xs text-slate-500">Clasificación de diagnósticos acumulados</p>
      </div>

      {!hasData ? (
        <div className="h-64 flex items-center justify-center text-sm text-slate-400">
          Sin diagnósticos registrados aún.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 items-center">
          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data}
                  dataKey="count"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={52}
                  outerRadius={82}
                  paddingAngle={4}
                >
                  {data.map((entry, idx) => (
                    <Cell
                      key={entry.name}
                      fill={
                        entry.category === 'HEALTHY'
                          ? '#24825c'
                          : theme.chartColors[(idx + 1) % theme.chartColors.length]
                      }
                    />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="space-y-2.5">
            {data.map((item, idx) => (
              <div key={item.name} className="flex items-center justify-between text-sm">
                <div className="flex items-center gap-2 min-w-0">
                  <span
                    className="w-3 h-3 rounded-full shrink-0"
                    style={{
                      backgroundColor:
                        item.category === 'HEALTHY'
                          ? '#24825c'
                          : theme.chartColors[(idx + 1) % theme.chartColors.length],
                    }}
                  />
                  <span className="truncate text-slate-700 font-medium">{item.name}</span>
                </div>
                <span className="font-bold text-slate-900 ml-2">{item.count}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
