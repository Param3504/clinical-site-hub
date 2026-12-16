import { useCallback, useEffect, useState, type FormEvent } from "react";
import { ApiError, createClient, getToken, listClients, setToken, type ClientRow } from "../lib/api";
import { slugify } from "../lib/id";

interface Props {
  onOpen: (client: ClientRow) => void;
}

function when(value: string | null): string {
  if (!value) return "Never";
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? "Never" : d.toLocaleString();
}

export function ClientList({ onOpen }: Props) {
  const [token, setTokenValue] = useState(getToken());
  const [rows, setRows] = useState<ClientRow[] | null>(null);
  const [error, setError] = useState("");
  const [name, setName] = useState("");
  const [slug, setSlug] = useState("");
  const [busy, setBusy] = useState(false);

  const refresh = useCallback(async () => {
    setError("");
    try {
      setRows(await listClients());
    } catch (e) {
      setRows(null);
      if (e instanceof ApiError && e.status === 401) setError("Enter a valid admin token.");
      else setError(e instanceof Error ? e.message : "Something went wrong");
    }
  }, []);

  useEffect(() => {
    if (token) void refresh();
  }, [token, refresh]);

  function signIn(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const value = String(new FormData(e.currentTarget).get("token") ?? "").trim();
    setToken(value);
    setTokenValue(value);
  }

  function signOut() {
    setToken("");
    setTokenValue("");
    setRows(null);
    setError("");
  }

  async function add(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const created = await createClient(name.trim(), slug || slugify(name));
      onOpen(created);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  }

  if (!token) {
    return (
      <div className="clients">
        <form className="group" onSubmit={signIn}>
          <h3>Admin sign in</h3>
          <div className="group-body">
            <div className="field">
              <label htmlFor="admin-token">Admin token</label>
              <input id="admin-token" name="token" type="password" autoComplete="off" />
            </div>
            {error && <p className="err">{error}</p>}
            <button type="submit" className="btn primary">
              Continue
            </button>
          </div>
        </form>
      </div>
    );
  }

  return (
    <div className="clients">
      <div className="clients-head">
        <h1>Clients</h1>
        <button type="button" className="btn ghost" onClick={signOut}>
          Sign out
        </button>
      </div>
      {error && (
        <p className="err banner" role="alert">
          {error}
        </p>
      )}
      <form className="group" onSubmit={add}>
        <h3>New client</h3>
        <div className="group-body">
          <div className="row">
            <div className="field">
              <label htmlFor="client-name">Name</label>
              <input id="client-name" value={name} onChange={(e) => setName(e.target.value)} required minLength={2} maxLength={120} />
            </div>
            <div className="field">
              <label htmlFor="client-slug">Site address</label>
              <input id="client-slug" value={slug} placeholder={slugify(name)} onChange={(e) => setSlug(slugify(e.target.value))} />
            </div>
          </div>
          <button type="submit" className="btn primary" disabled={busy || name.trim().length < 2}>
            Create client
          </button>
        </div>
      </form>
      {rows && rows.length === 0 && <p className="muted">No clients yet.</p>}
      {rows && rows.length > 0 && (
        <table className="client-table">
          <thead>
            <tr>
              <th>Client</th>
              <th>Versions</th>
              <th>Last published</th>
              <th>Site</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {rows.map((c) => (
              <tr key={c.id}>
                <td>
                  <b>{c.name}</b>
                  <br />
                  <small className="muted">{c.slug}</small>
                </td>
                <td>{c.version_count}</td>
                <td>{when(c.last_published_at)}</td>
                <td>
                  {c.site_url ? (
                    <a href={c.site_url} target="_blank" rel="noreferrer">
                      {c.custom_domain || c.site_url.replace(/^https?:\/\//, "")}
                    </a>
                  ) : (
                    "Not published"
                  )}
                </td>
                <td>
                  <button type="button" className="btn" onClick={() => onOpen(c)}>
                    Open
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
