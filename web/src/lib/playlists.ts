import { api, API_BASE } from './api';
import type { SongDetail } from './songs';

export interface Playlist {
  id_playlist: string;
  name: string;
  description: string | null;
  song_count: number;
  cover_route: string | null;
  is_favorite: boolean;
  created_at: string;
}

/**
 * Get all playlists.
 * NOTE: The backend has no "list all playlists" endpoint.
 * This returns an empty array for SSR. The sidebar populates itself
 * client-side by reading playlist IDs from localStorage (stored on create).
 */
export async function getPlaylists(cookieHeader: string = ''): Promise<Playlist[]> {
  try {
    const res = await fetch(`${API_BASE}/api/playlist/user`, {
      credentials: 'include',
      headers: { cookie: cookieHeader },
    });
    if (!res.ok) return [];
    return res.json();
  } catch {
    return [];
  }
}

/** Create a new playlist */
export async function createPlaylist(name: string, description?: string): Promise<{ id_playlist: string; message: string }> {
  return api('/api/playlist/create', {
    method: 'POST',
    body: JSON.stringify({ name, description: description ?? null }),
  });
}

/** Update playlist metadata */
export async function updatePlaylist(
  playlistId: string,
  data: { name?: string; description?: string; is_favorite?: boolean }
): Promise<{ message: string }> {
  return api(`/api/playlist/update/${playlistId}`, {
    method: 'PUT',
    body: JSON.stringify(data),
  });
}

/** Delete a playlist */
export async function deletePlaylist(playlistId: string): Promise<{ message: string }> {
  return api(`/api/playlist/delete/${playlistId}`, {
    method: 'DELETE',
  });
}

/** Get all songs in a playlist */
export async function getPlaylistSongs(playlistId: string, cookieHeader: string = ''): Promise<SongDetail[]> {
  try {
    const res = await fetch(`${API_BASE}/api/playlist/get/${playlistId}`, {
      credentials: 'include',
      headers: { cookie: cookieHeader },
    });
    if (!res.ok) return [];
    return res.json();
  } catch {
    return [];
  }
}

/** Add a song to a playlist */
export async function addSongToPlaylist(playlistId: string, songId: string): Promise<{ message: string }> {
  return api(`/api/playlist/add_song/${playlistId}?song_id=${songId}`, {
    method: 'POST',
  });
}

/** Reorder a song within a playlist */
export async function reorderSong(playlistId: string, songId: string, newOrder: number): Promise<{ message: string }> {
  return api(`/api/playlist/reorder/${playlistId}/songs/${songId}?new_order=${newOrder}`, {
    method: 'PUT',
  });
}
