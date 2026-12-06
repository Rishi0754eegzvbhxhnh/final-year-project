import { ReactNode } from "react";
import { ArrowUp, ArrowDown, Minus } from "lucide-react";
import { cn } from "@/lib/utils";

interface KPICardProps {
  title: string;
  value: string | number;
  unit?: string;
  trend?: "up" | "down" | "flat";
  trendValue?: string | number;
  icon?: ReactNode;
  color?: "blue" | "green" | "orange" | "red" | "purple";
  className?: string;
  loading?: boolean;
}

export function KPICard({
  title,
  value,
  unit,
  trend,
  trendValue,
  icon,
  color = "blue",
  className,
  loading,
}: KPICardProps) {
  const colorClasses = {
    blue: "bg-blue-50 dark:bg-blue-900/20 text-blue-600 dark:text-blue-400",
    green: "bg-green-50 dark:bg-green-900/20 text-green-600 dark:text-green-400",
    orange: "bg-orange-50 dark:bg-orange-900/20 text-orange-600 dark:text-orange-400",
    red: "bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400",
    purple: "bg-purple-50 dark:bg-purple-900/20 text-purple-600 dark:text-purple-400",
  };

  const trendColors = {
    up: "text-green-600 dark:text-green-400",
    down: "text-red-600 dark:text-red-400",
    flat: "text-gray-600 dark:text-gray-400",
  };

  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-xl border bg-white dark:bg-zinc-900 p-6 transition-all hover:shadow-md",
        "border-gray-200 dark:border-zinc-800",
        className
      )}
    >
      {/* Background Icon */}
      {icon && (
        <div
          className={cn(
            "absolute top-4 right-4 opacity-10",
            colorClasses[color]
          )}
        >
          <div className="text-4xl">{icon}</div>
        </div>
      )}

      {/* Content */}
      <div className="relative z-10">
        <p className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-2">
          {title}
        </p>

        {loading ? (
          <div className="h-8 bg-gray-200 dark:bg-zinc-800 rounded animate-pulse" />
        ) : (
          <div className="flex items-baseline gap-2 mb-3">
            <span className="text-3xl font-bold text-gray-900 dark:text-white">
              {value}
            </span>
            {unit && (
              <span className="text-sm text-gray-500 dark:text-gray-400">
                {unit}
              </span>
            )}
          </div>
        )}

        {/* Trend */}
        {trend && trendValue && (
          <div
            className={cn(
              "flex items-center gap-1 text-sm font-medium",
              trendColors[trend]
            )}
          >
            {trend === "up" && <ArrowUp className="h-4 w-4" />}
            {trend === "down" && <ArrowDown className="h-4 w-4" />}
            {trend === "flat" && <Minus className="h-4 w-4" />}
            <span>{trendValue}</span>
            <span className="text-gray-500 dark:text-gray-400">vs last 7d</span>
          </div>
        )}
      </div>
    </div>
  );
}
