export const queryKeys = {
  models: ["models"] as const,
  model: (id: string) => ["models", id] as const,
  monitoringRuns: (modelId: string) => ["models", modelId, "monitoring-runs"] as const,
  metrics: (modelId: string, metric: string) =>
    ["models", modelId, "metrics", metric] as const,
  alerts: (modelId: string) => ["models", modelId, "alerts"] as const,
} as const;
