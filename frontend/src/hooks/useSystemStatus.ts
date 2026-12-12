import { useQuery } from "@tanstack/react-query";
import { getSystemStatus } from "@/services/api";

export function useSystemStatus() {
  return useQuery({
    queryKey: ["system", "status"],
    queryFn: ({ signal }) => getSystemStatus(signal),
    staleTime: 15_000,
    refetchInterval: 30_000,
    retry: 1,
    retryDelay: 500,
  });
}
