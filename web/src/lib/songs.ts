import { api, coverUrl, songStreamUrl } from './api';

export interface SongDetail {
  id_song: string;
  title: string;
  song_year: number | null;
  duration: number;
  file_route: string;
  cover_route: string | null;
  playbacks_count: number;
  authors: string | null;
  albums: string | null;
  genres: string | null;
  sort_order?: number;
}

export interface SearchResults {
  songs: SongDetail[];
  authors: { name: string }[] | Record<string, string>;
  playlists: { name: string }[] | Record<string, string>;
  genres: { name: string }[] | Record<string, string>;
}

/** Search across songs, authors, playlists, and genres */
export async function searchSongs(query: string): Promise<SearchResults> {
  return api<SearchResults>(`/api/songs/get/${encodeURIComponent(query)}`);
}

/** Get all songs */
export async function getAllSongs(): Promise<SongDetail[]> {
  return api<SongDetail[]>('/api/songs/all');
}

/** Format seconds as mm:ss */
export function formatDuration(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return `${m}:${s.toString().padStart(2, '0')}`;
}

/** Get the audio stream URL for a song */
export { songStreamUrl, coverUrl };

/** Add songs from YouTube links */
export async function addFromYouTube(links: string[]): Promise<{ songs: string[]; procesed: number }> {
  return api('/api/songs/add/youtube', {
    method: 'POST',
    body: JSON.stringify({ links }),
  });
}

/** Upload music files from device */
export async function uploadFiles(files: FileList): Promise<{ songs: string[]; procesed: number }> {
  const formData = new FormData();
  for (const file of Array.from(files)) {
    formData.append('files', file);
  }
  return api('/api/songs/add/device', {
    method: 'POST',
    body: formData,
    raw: true,
  });
}
