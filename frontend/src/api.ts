import type { Analysis } from './types';

const base = () => (import.meta.env.VITE_API_URL || '').replace(/\/$/, '');

export type FailureKind = 'network' | 'timeout' | 'rate-limit' | 'busy' | 'server' | 'invalid';

/** A failure the UI can explain without technical detail. */
export class ApiError extends Error {
  constructor(public kind: FailureKind, message: string) { super(message); this.name = 'ApiError'; }
}

const messages: Record<FailureKind, string> = {
  network: 'Could not reach the BriefReady service. It may be starting up (free hosting can take up to a minute) or your connection may be offline. Please retry.',
  timeout: 'The analysis took too long to respond. Please retry.',
  'rate-limit': 'BriefReady is receiving too many requests right now. Wait a minute and retry.',
  busy: 'The analysis queue is full. Please retry in a few seconds.',
  server: 'The BriefReady service hit an unexpected error. Please retry.',
  invalid: 'Enter 1–6,000 characters and accept the privacy notice.',
};

/** Wakes a sleeping free-tier backend before the first analysis. */
export async function warmUp(attempts = 4): Promise<boolean> {
  for (let attempt = 0; attempt < attempts; attempt++) {
    try {
      const response = await fetch(base() + '/health', {signal: AbortSignal.timeout(25000)});
      if (response.ok) return true;
    } catch { /* still starting */ }
  }
  return false;
}

async function request(text: string): Promise<Analysis> {
  let response: Response;
  try {
    response = await fetch(base() + '/analyse', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({text, consent: true}), signal: AbortSignal.timeout(62000),
    });
  } catch (failure) {
    const name = failure instanceof Error ? failure.name : '';
    throw new ApiError(name === 'TimeoutError' || name === 'AbortError' ? 'timeout' : 'network',
      messages[name === 'TimeoutError' || name === 'AbortError' ? 'timeout' : 'network']);
  }
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const kind: FailureKind = response.status === 429 ? 'rate-limit' : response.status === 503 ? 'busy' :
      response.status === 422 || response.status === 413 || response.status === 415 ? 'invalid' :
      response.status === 408 ? 'timeout' : 'server';
    throw new ApiError(kind, kind === 'invalid' && typeof body?.detail === 'string' ? body.detail : messages[kind]);
  }
  try {
    return await response.json() as Analysis;
  } catch {
    throw new ApiError('server', messages.server);
  }
}

/** Analyse a request; after a network failure, wake the service and retry once. */
export async function analyse(text: string, onRetry?: () => void): Promise<Analysis> {
  try {
    return await request(text);
  } catch (failure) {
    if (!(failure instanceof ApiError) || failure.kind !== 'network') throw failure;
    onRetry?.();
    if (!await warmUp(3)) throw failure;
    return request(text);
  }
}
