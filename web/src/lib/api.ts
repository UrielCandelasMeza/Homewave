/**
 * Base API client for Homewave.
 * All requests use credentials: 'include' so the auth_token cookie is sent automatically.
 */

export const API_BASE = "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

interface FetchOptions extends RequestInit {
  /** If true, do not serialize body as JSON (used for FormData uploads) */
  raw?: boolean;
}

export async function api<T = unknown>(
  path: string,
  options: FetchOptions = {},
): Promise<T> {
  const { raw, ...fetchOptions } = options;

  const headers: Record<string, string> = {
    ...((fetchOptions.headers as Record<string, string>) ?? {}),
  };

  // Set content-type only for JSON payloads
  if (!raw && fetchOptions.body && !(fetchOptions.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_BASE}${path}`, {
    credentials: "include",
    ...fetchOptions,
    headers,
  });

  if (!res.ok) {
    let message = `HTTP ${res.status}`;
    try {
      const json = await res.json();
      message = json.detail ?? json.message ?? message;
    } catch {
      // non-JSON error
    }
    throw new ApiError(res.status, message);
  }

  // Streaming endpoints return binary — return Response directly if needed
  const contentType = res.headers.get("content-type") ?? "";
  if (contentType.startsWith("audio/") || contentType.startsWith("image/")) {
    return res as unknown as T;
  }

  return res.json() as Promise<T>;
}

/** Returns the direct URL for streaming a song's audio */
export function songStreamUrl(songId: string): string {
  return `${API_BASE}/api/songs/stream/song/${songId}`;
}

/** Returns the direct URL for a song's cover image */
export function coverUrl(songId: string): string {
  return `${API_BASE}/api/songs/stream/cover/${songId}`;
}
