import type { Analysis } from './types';

const base = () => (import.meta.env.VITE_API_URL || '').replace(/\/$/, '');

/** Wakes a sleeping free-tier backend before the first analysis. */
export async function warmUp(): Promise<boolean> {
  for (let attempt = 0; attempt < 4; attempt++) {
    try {
      const response = await fetch(base() + '/health', {signal: AbortSignal.timeout(25000)});
      if (response.ok) return true;
    } catch { /* still starting */ }
  }
  return false;
}

export async function analyse(text: string): Promise<Analysis> {
  const response = await fetch(base() + '/analyse', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({text, consent: true}), signal: AbortSignal.timeout(62000),
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(typeof body?.detail === 'string' ? body.detail : 'The analysis service is unavailable. Try again.');
  }
  return response.json();
}
