interface FactorCompareBarProps {
  label: string;
  value1: number;
  value2: number;
  max: number;
  winner: 1 | 2 | 0;
}

export default function FactorCompareBar({ label, value1, value2, max, winner }: FactorCompareBarProps) {
  return (
    <div>
      <div className="flex items-center justify-between text-sm">
        <span className="font-medium text-zinc-300">{label}</span>
        <div className="flex items-center gap-2 text-xs">
          <span className={winner === 1 ? "font-semibold text-amber-300" : "text-zinc-500"}>{value1}</span>
          <span className="text-zinc-600">vs</span>
          <span className={winner === 2 ? "font-semibold text-indigo-300" : "text-zinc-500"}>{value2}</span>
        </div>
      </div>
      <div className="relative mt-1 h-2 overflow-hidden rounded-full bg-zinc-800">
        <div className="absolute inset-y-0 left-0 w-1/2 pr-0.5">
          <div
            className="h-full rounded-l-full bg-amber-400"
            style={{ width: `${Math.min(100, (value1 / max) * 100)}%` }}
          />
        </div>
        <div className="absolute inset-y-0 right-0 w-1/2 pl-0.5">
          <div
            className="ml-auto h-full rounded-r-full bg-indigo-400"
            style={{ width: `${Math.min(100, (value2 / max) * 100)}%` }}
          />
        </div>
        <div className="absolute inset-y-0 left-1/2 w-px bg-zinc-600" />
      </div>
    </div>
  );
}
