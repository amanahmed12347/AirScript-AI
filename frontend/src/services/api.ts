import axios from "axios";
import { api } from "./http";
import type { SystemStatus } from "@/types/system";

export async function getSystemStatus(
  signal?: AbortSignal,
): Promise<SystemStatus> {
  try {
    const { data } = await api.get<SystemStatus>("system/status/", { signal });
    if (data.backend !== "available" || typeof data.version !== "string") {
      throw new Error("Invalid status response");
    }
    return data;
  } catch (error) {
    if (axios.isCancel(error)) throw error;
    throw new Error("AirScript could not reach the Django status endpoint.", {
      cause: error,
    });
  }
}
