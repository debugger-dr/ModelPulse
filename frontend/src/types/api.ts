/**
 * Hand-written mirror of the backend API contract for Phase 0. These types are replaced
 * by `openapi-typescript`-generated definitions in Phase 6.
 */

export type TaskType = "classification" | "regression";
export type ModelStatus = "active" | "inactive" | "archived";

export interface ModelRead {
  id: string;
  name: string;
  version: string;
  task_type: TaskType;
  status: ModelStatus;
  description: string | null;
  created_at: string;
  updated_at: string;
}

export interface MetricPointRead {
  recorded_at: string;
  value: number;
}

export interface MetricSeriesRead {
  metric_name: string;
  points: MetricPointRead[];
}

export interface PageMeta {
  total: number;
  limit: number;
  offset: number;
}

export interface Paginated<T> {
  items: T[];
  meta: PageMeta;
}
