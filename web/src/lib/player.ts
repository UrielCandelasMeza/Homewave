/**
 * Homewave Audio Player
 * Singleton vanilla-JS state manager.
 * Communicates with the Player UI component via custom DOM events.
 *
 * Events dispatched on `document`:
 *  - hw:songchange   — detail: { song: SongDetail }
 *  - hw:play         — detail: { song: SongDetail }
 *  - hw:pause        — no detail
 *  - hw:timeupdate   — detail: { currentTime, duration }
 *  - hw:ended        — no detail
 *  - hw:queuechange  — detail: { queue: SongDetail[] }
 */

export interface SongDetail {
  id_song: string;
  title: string;
  song_year?: number | null;
  duration: number;
  cover_route?: string | null;
  authors?: string | null;
  albums?: string | null;
  genres?: string | null;
}

import { API_BASE } from './api';

function emit(name: string, detail?: unknown) {
  document.dispatchEvent(new CustomEvent(name, { detail, bubbles: true }));
}

class HWPlayer {
  private audio: HTMLAudioElement;
  private _queue: SongDetail[] = [];
  private _currentIndex = -1;
  private _isPlaying = false;

  constructor() {
    // Use the <audio> element injected by Player.astro
    // or create one if running in a non-layout context.
    const existing = document.getElementById('hw-audio') as HTMLAudioElement | null;
    this.audio = existing ?? new Audio();
    this.audio.id = 'hw-audio';
    this.audio.crossOrigin = 'use-credentials';
    this.audio.preload = 'auto';
    if (!existing) document.body.appendChild(this.audio);

    this.audio.addEventListener('timeupdate', () => {
      emit('hw:timeupdate', {
        currentTime: this.audio.currentTime,
        duration: this.audio.duration || 0,
      });
    });

    this.audio.addEventListener('ended', () => {
      emit('hw:ended');
      this.next();
    });

    this.audio.addEventListener('play', () => {
      this._isPlaying = true;
      emit('hw:play', { song: this.currentSong });
    });

    this.audio.addEventListener('pause', () => {
      this._isPlaying = false;
      emit('hw:pause');
    });
  }

  get currentSong(): SongDetail | null {
    return this._queue[this._currentIndex] ?? null;
  }

  get isPlaying(): boolean {
    return this._isPlaying;
  }

  get queue(): SongDetail[] {
    return this._queue;
  }

  get currentTime(): number {
    return this.audio.currentTime;
  }

  get duration(): number {
    return this.audio.duration || 0;
  }

  /** Play a specific song immediately (replaces queue) */
  play(song: SongDetail) {
    this._queue = [song];
    this._currentIndex = 0;
    this._loadAndPlay();
    emit('hw:songchange', { song });
    emit('hw:queuechange', { queue: this._queue });
  }

  /** Play a whole list of songs starting from index 0 */
  playList(songs: SongDetail[], startIndex = 0) {
    this._queue = [...songs];
    this._currentIndex = startIndex;
    this._loadAndPlay();
    emit('hw:songchange', { song: this.currentSong });
    emit('hw:queuechange', { queue: this._queue });
  }

  /** Append a song to the queue */
  addToQueue(song: SongDetail) {
    this._queue.push(song);
    emit('hw:queuechange', { queue: this._queue });
  }

  /** Toggle play/pause */
  toggle() {
    if (this._isPlaying) {
      this.audio.pause();
    } else {
      this.audio.play().catch(console.error);
    }
  }

  pause() {
    this.audio.pause();
  }

  resume() {
    this.audio.play().catch(console.error);
  }

  next() {
    if (this._currentIndex < this._queue.length - 1) {
      this._currentIndex++;
      this._loadAndPlay();
      emit('hw:songchange', { song: this.currentSong });
    }
  }

  previous() {
    // If more than 3 seconds played, restart current song
    if (this.audio.currentTime > 3) {
      this.audio.currentTime = 0;
      return;
    }
    if (this._currentIndex > 0) {
      this._currentIndex--;
      this._loadAndPlay();
      emit('hw:songchange', { song: this.currentSong });
    }
  }

  seek(time: number) {
    this.audio.currentTime = time;
  }

  setVolume(vol: number) {
    this.audio.volume = Math.max(0, Math.min(1, vol));
  }

  clearQueue() {
    this._queue = [];
    this._currentIndex = -1;
    this.audio.pause();
    this.audio.src = '';
    emit('hw:queuechange', { queue: [] });
  }

  private _loadAndPlay() {
    const song = this.currentSong;
    if (!song) return;
    this.audio.src = `${API_BASE}/api/songs/stream/song/${song.id_song}`;
    this.audio.load();
    this.audio.play().catch(console.error);
  }
}

// ─── Singleton ───
let playerInstance: HWPlayer | null = null;

export function getPlayer(): HWPlayer {
  if (!playerInstance) {
    playerInstance = new HWPlayer();
  }
  return playerInstance;
}
