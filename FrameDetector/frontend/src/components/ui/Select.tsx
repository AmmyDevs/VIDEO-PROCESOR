import { cn } from "../../lib/utils";

interface SelectProps extends React.SelectHTMLAttributes<HTMLSelectElement> {
  label: string;
  options: { value: number; label: string }[];
}

export function Select({ label, options, className, ...props }: SelectProps) {
  return (
    <div className="space-y-1">
      <label className="text-xs font-medium text-sahara-600">{label}</label>
      <select
        className={cn(
          "w-full rounded-lg border border-sahara-200 bg-white px-3 py-1.5 text-sm text-sahara-700",
          "focus:outline-none focus:ring-2 focus:ring-sahara-400/30 focus:border-sahara-400",
          className,
        )}
        {...props}
      >
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    </div>
  );
}
