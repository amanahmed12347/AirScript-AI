import { isAxiosError } from "axios";
import { api } from "./http";

export interface WritingSession {
  public_id: string;
  title: string;
  status: "created" | "active" | "paused" | "completed" | "cancelled";
  created_at: string;
}

export interface SessionPage {
  count: number;
  previous: string | null;
  next: string | null;
  results: WritingSession[];
}

export interface WorkspacePreferences {
  camera_preference?: "system" | "front" | "rear";
  preferred_hand: "left" | "right";
  drawing_thickness: number;
}

export async function getSessions(page: number, signal?: AbortSignal) {
  const result = await api.get<SessionPage>("sessions/", {
    params: { page },
    signal,
  });
  return result.data;
}

export async function createSession(title: string) {
  const result = await api.post<WritingSession>("sessions/", { title });
  return result.data;
}

export async function getPreferences(signal?: AbortSignal) {
  const result = await api.get<WorkspacePreferences>("preferences/", {
    signal,
  });
  return result.data;
}

export async function savePreferences(data: Partial<WorkspacePreferences>) {
  const result = await api.patch<WorkspacePreferences>("preferences/", data);
  return result.data;
}

export function persistenceError(error: unknown) {
  if (isAxiosError(error) && error.response?.status === 400) {
    const messages: unknown[] = Object.values(error.response.data ?? {});
    const first = messages.flat().find((value) => typeof value === "string");
    return typeof first === "string"
      ? first
      : "Check the values and try again.";
  }
  if (isAxiosError(error) && error.response?.status === 503) {
    return "MySQL storage is unavailable. Try again once the database reconnects.";
  }
  if (isAxiosError(error) && error.response?.status === 403) {
    return "This action requires the local workspace. Refresh and try again.";
  }
  return "The workspace could not connect to Django.";
}
