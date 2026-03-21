type StatusPillProps = {
  tone: "neutral" | "warm" | "cool" | "success";
  children: React.ReactNode;
};

const toneClasses: Record<StatusPillProps["tone"], string> = {
  neutral: "bg-white/70 text-foreground",
  warm: "bg-[#ffe1d5] text-[#8d3a14]",
  cool: "bg-[#d9f3ef] text-[#0f5b52]",
  success: "bg-[#dff4e5] text-[#14532d]",
};

export function StatusPill({ tone, children }: StatusPillProps) {
  return <span className={`inline-flex rounded-full px-3 py-1 text-xs font-medium ${toneClasses[tone]}`}>{children}</span>;
}
