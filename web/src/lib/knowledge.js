import { useEffect, useState } from 'react';

const API = import.meta.env?.VITE_DENTAI_API || '/api';

export function knowledgeUrl(corpus, resource = '', params = {}) {
  const search = new URLSearchParams(params).toString();
  return `${API}/knowledge/${corpus}${resource ? `/${resource}` : ''}${search ? `?${search}` : ''}`;
}

export async function fetchKnowledge(url, { method = 'GET', body, signal } = {}) {
  const response = await fetch(url, {
    method, signal, cache: 'no-store',
    headers: body ? { 'Content-Type': 'application/json' } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json().catch(() => null);
  if (!response.ok || !data) {
    throw new Error(typeof data?.detail === 'string' ? data.detail : `The Knowledge Base request failed (${response.status}).`);
  }
  return data;
}

export function useKnowledgeGet(url, revision = 0) {
  const [result, setResult] = useState(null);
  useEffect(() => {
    if (!url) return;
    const request = new AbortController();
    fetchKnowledge(url, { signal: request.signal })
      .then(data => { if (!request.signal.aborted) setResult({ url, revision, data }); })
      .catch(error => { if (!request.signal.aborted) setResult({ url, revision, error: error.message }); });
    return () => request.abort();
  }, [url, revision]);
  return result?.url === url && result.revision === revision ? result : {};
}
