import axios from "axios";
import { useQuery, QueryClient } from "@tanstack/react-query";
export const cache = new QueryClient({
  defaultOptions: { queries: { retry: false } },
});
export const api = axios.create({ baseURL: "/api/v1/" });
api.interceptors.request.use((c) => {
  c.headers.Authorization = "Bearer " + sessionStorage.token;
  return c;
});
api.interceptors.response.use(
  (r) => r,
  (e) => {
    if (e.response?.status === 401) {
      sessionStorage.clear();
      location.reload();
    } else alert(JSON.stringify(e.response?.data?.detail || e.message));
    return Promise.reject(e);
  },
);
export const refresh = () => cache.invalidateQueries();
export function useData(path: string, interval = 0) {
  return useQuery({
    queryKey: [path],
    queryFn: async () => (await api.get(path)).data,
    refetchInterval: interval || false,
    enabled: !!path,
  }).data;
}
export async function blob(path: string) {
  return URL.createObjectURL(
    (await api.get(path, { responseType: "blob" })).data,
  );
}
export async function download(path: string, name: string) {
  let a = document.createElement("a");
  a.href = await blob(path);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
