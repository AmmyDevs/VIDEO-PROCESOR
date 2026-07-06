import { cn } from "../../lib/utils";

interface BadgeProps {
  variant?: "success" | "error" | "warning" | "neutral";
  children: React.ReactNode;
  id?: string;
}

const colors = {
  success: "bg-green-100 text-green-800",
  error: "bg-red-100 text-red-800",
  warning: "bg-amber-100 text-amber-800",
  neutral: "bg-sahara-100 text-sahara-600",
};

export function Badge({ variant = "neutral", children, id }: BadgeProps) {
  return (
    <span
      id={id}
      className={cn(
        "inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium",
        colors[variant],
      )}
    >
      {children}
    </span>
  );
}
