import type { Clinic } from "../model/clinic";

export const API_URL = (import.meta.env.VITE_API_URL ?? "").replace(/\/+$/, "");

const TOKEN_KEY = "clinical-site-hub:admin-token";

export interface ClientRow {
  id: number;
  slug: string;
  name: string;
  status: string;
  site_url: string | null;
  last_published_at: string | null;
  custom_domain: string | null;
  version_count: number;
}

export interface PublishResult {
  client: ClientRow;
  version: number;
}

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string
  ) {
    super(message);
  }
}

export function getToken(): string {
  try {
    return sessionStorage.getItem(TOKEN_KEY) ?? "";
  } catch {
    return "";
  }
}

export function setToken(token: string): void {
  try {
    if (token) sessionStorage.setItem(TOKEN_KEY, token);
    else sessionStorage.removeItem(TOKEN_KEY);
  } catch {
    return;
  }
}

async function call<T>(path: string, init: RequestInit = {}): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${getToken()}`, ...init.headers }
    });
  } catch {
    throw new ApiError(0, "Could not reach the server");
  }
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      const detail = body?.detail;
      if (typeof detail === "string") message = detail;
      else if (detail?.message) message = detail.message;
      else if (Array.isArray(detail) && detail[0]?.msg) message = detail[0].msg;
    } catch {
      message = `Request failed (${res.status})`;
    }
    throw new ApiError(res.status, message);
  }
  return (await res.json()) as T;
}

export const listClients = () => call<ClientRow[]>("/clients");

export const createClient = (name: string, slug: string) =>
  call<ClientRow>("/clients", { method: "POST", body: JSON.stringify({ name, slug }) });

export const loadClientDraft = (id: number) => call<{ data: Partial<Clinic> }>(`/clients/${id}/draft`);

export const saveClientDraft = (id: number, clinic: Clinic) =>
  call<{ data: Clinic }>(`/clients/${id}/draft`, { method: "PUT", body: JSON.stringify(clinic) });

export const publishClient = (id: number) => call<PublishResult>(`/clients/${id}/publish`, { method: "POST" });
