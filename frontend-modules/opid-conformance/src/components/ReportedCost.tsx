import { Tooltip } from "@r4pm/components/ui";
import { TriangleAlertIcon } from "lucide-react";

// Shown when oCoCoMoT reports another cost than its alignment's moves add up to: its edit
// distance miscounts log moves before the first model step (examples/running-example).
export default function ReportedCost({
  cost,
  reported,
  size = 16,
}: {
  cost: number | null | undefined;
  reported: number | null | undefined;
  size?: number;
}) {
  if (cost == null || reported == null || reported === cost) return null;
  return (
    <Tooltip
      content={`oCoCoMoT reports a cost of ${reported}; the moves of its alignment cost ${cost}.`}
    >
      <TriangleAlertIcon
        size={size}
        color="var(--amber-9)"
        aria-label={`oCoCoMoT reports ${reported}`}
        style={{ flex: "none" }}
      />
    </Tooltip>
  );
}
