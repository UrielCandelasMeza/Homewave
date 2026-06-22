import { api } from './api';

export interface AuthUser {
  id: string;
  username: string;
}

export interface LoginResponse {
  success: boolean;
  user: AuthUser;
}

export interface RegisterResponse {
  success: boolean;
  message: string;
  id: string;
}

export interface VerifyResponse {
  success: boolean;
  user: AuthUser;
}

/** Login a user and receive the auth_token cookie */
export async function login(username: string, password: string): Promise<LoginResponse> {
  return api<LoginResponse>('/api/auth/login', {
    method: 'POST',
    body: JSON.stringify({ username, password }),
  });
}

/** Register a new user */
export async function register(username: string, password: string): Promise<RegisterResponse> {
  return api<RegisterResponse>('/api/auth/register', {
    method: 'POST',
    body: JSON.stringify({ username, password }),
  });
}

/**
 * Verify the current session (server-side use).
 * Pass the raw Cookie header string from the incoming Astro request.
 */
export async function verifySession(cookieHeader: string = ''): Promise<VerifyResponse | null> {
  try {
    const res = await fetch('http://localhost:8000/api/auth/verify', {
      credentials: 'include',
      headers: { cookie: cookieHeader },
    });
    if (!res.ok) return null;
    return res.json();
  } catch {
    return null;
  }
}
