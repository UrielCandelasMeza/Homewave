import { api } from './api';

import { API_BASE } from './api';

export interface Album {
  id_album: string;
  name: string;
  cover_route: string | null;
  description: string | null;
  release_date: string | null;
}

/** Get all albums (server-side capable) */
export async function getAlbums(cookieHeader: string = ''): Promise<Album[]> {
  try {
    const res = await fetch(`${API_BASE}/api/album/get`, {
      credentials: 'include',
      headers: { cookie: cookieHeader },
    });
    if (!res.ok) return [];
    return res.json();
  } catch {
    return [];
  }
}

/** Get a single album by ID */
export async function getAlbum(albumId: string, cookieHeader: string = ''): Promise<Album | null> {
  try {
    const res = await fetch(`${API_BASE}/api/album/get/${albumId}`, {
      credentials: 'include',
      headers: { cookie: cookieHeader },
    });
    if (!res.ok) return null;
    return res.json();
  } catch {
    return null;
  }
}

/** Create an album */
export async function createAlbum(data: {
  name: string;
  cover_route?: string;
  description?: string;
  release_date?: string;
}): Promise<{ id_album: string; message: string }> {
  return api('/api/album/create', {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

/** Update an album */
export async function updateAlbum(
  albumId: string,
  data: { name?: string; cover_route?: string; description?: string; release_date?: string }
): Promise<{ message: string }> {
  return api(`/api/album/update/${albumId}`, {
    method: 'PUT',
    body: JSON.stringify(data),
  });
}

/** Delete an album */
export async function deleteAlbum(albumId: string): Promise<{ message: string }> {
  return api(`/api/album/delete/${albumId}`, { method: 'DELETE' });
}
