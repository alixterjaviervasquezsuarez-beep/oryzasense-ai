import { Sprout } from "lucide-react";

export function BrandLogo({ darkSidebar = true }) {
    return (
        <div className="flex items-center gap-3 select-none">
            <div
                className={`w-10 h-10 rounded-xl flex items-center justify-center shadow-sm ${darkSidebar
                        ? "bg-forest-600 text-white ring-1 ring-white/15"
                        : "bg-forest-900 text-white"
                    }`}
            >
                <Sprout className="w-5 h-5" />
            </div>
            <div className="leading-tight">
                <div
                    className={`font-bold text-base tracking-tight ${darkSidebar ? "text-white" : "text-forest-950"
                        }`}
                >
                    OryzaSense AI
                </div>
                <div
                    className={`text-[11px] font-medium ${darkSidebar ? "text-emerald-200/80" : "text-slate-500"
                        }`}
                >
                    Agricultura de Precisión
                </div>
            </div>
        </div>
    );
}