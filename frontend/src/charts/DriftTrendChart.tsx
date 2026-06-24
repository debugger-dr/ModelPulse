import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { MetricSeriesRead } from "@/types/api";

interface DriftTrendChartProps {
  series: MetricSeriesRead;
}

export function DriftTrendChart({ series }: DriftTrendChartProps): JSX.Element {
  const data = series.points.map((point) => ({
    timestamp: point.recorded_at,
    value: point.value,
  }));

  return (
    <ResponsiveContainer width="100%" height={280}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="timestamp" />
        <YAxis />
        <Tooltip />
        <Line type="monotone" dataKey="value" dot={false} strokeWidth={2} />
      </LineChart>
    </ResponsiveContainer>
  );
}
