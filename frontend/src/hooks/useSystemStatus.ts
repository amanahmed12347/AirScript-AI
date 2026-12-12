import { useQuery } from "@tanstack/react-query";
import { getSystemStatus } from "@/services/api";

export function useSystemStatus() {
  return useQuery({
    queryKey: ["system", "status"],
    queryFn: ({ signal }) => getSystemStatus(signal),
    // The local API can remain reachable when the browser reports no internet.
    networkMode: "always",
    staleTime: 15_000,
    refetchInterval: 30_000,
    retry: 1,
    retryDelay: 500,
  });
}
