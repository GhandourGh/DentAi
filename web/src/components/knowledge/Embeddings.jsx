import { useEffect, useMemo, useState } from 'react';
import { Search } from 'lucide-react';
import { fetchKnowledge, knowledgeUrl } from '../../lib/knowledge.js';
import { Button, Segmented } from '../ui.jsx';
import { ErrorMessage, PICKER } from './parts.jsx';

const MODES = [{ id: 'chunk', name: 'Compare chunks' }, { id: 'query', name: 'Try a query' }];
const scoreText = value => value.toFixed(3);

function useComparison(corpus, revision, request) {
  const [result, setResult] = useState(null);
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    if (!request) return;
    const controller = new AbortController();
    fetchKnowledge(knowledgeUrl(corpus, 'compare'), { method: 'POST', body: request, signal: controller.signal })
      .then(data => {
        if (!controller.signal.aborted) setResult({ request, revision, retry, data });
      })
      .catch(error => {
        if (!controller.signal.aborted) setResult({ request, revision, retry, error: error.message });
      });
    return () => controller.abort();
  }, [corpus, revision, request, retry]);
  const active = result?.request === request && result.revision === revision && result.retry === retry ? result : {};
  return { ...active, retry: () => setRetry(n => n + 1) };
}

export function Embeddings({ corpus, catalog, source, chunks, anchor, onAnchor, onRefresh }) {
  const [mode, setMode] = useState(chunks.length ? 'chunk' : 'query');
  const [query, setQuery] = useState('');
  const [submitted, setSubmitted] = useState('');
  const [selected, setSelected] = useState(null);
  const anchorId = (chunks.find(chunk => chunk.id === anchor) ?? chunks[0])?.id;
  const request = useMemo(() => {
    if (mode === 'chunk') return anchorId ? { chunk_id: anchorId } : null;
    return submitted ? { query: submitted } : null;
  }, [mode, anchorId, submitted]);
  const comparison = useComparison(corpus, catalog.revision, request);
  const names = new Map(catalog.documents.map(doc => [doc.name, doc.title]));
  const byId = new Map(catalog.chunks.map(chunk => [chunk.id, chunk]));
  const label = chunk => `${names.get(chunk.source) ?? chunk.source} #${chunk.ordinal} · ${chunk.heading || 'Untitled passage'}`;
  const baseId = mode === 'chunk' ? anchorId : null;
  const changed = comparison.data && comparison.data.revision !== catalog.revision;
  const neighbors = changed ? [] : comparison.data?.neighbors ?? [];
  const pair = neighbors.find(hit => hit.id === selected) ?? neighbors[0];
  const other = pair && byId.get(pair.id);
  const anchorChunk = baseId && byId.get(baseId);

  if (!catalog.chunks.length) return <p className="text-slate">This collection has no embeddings yet.</p>;
  return (
    <div className="flex min-w-0 flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Segmented label="Embedding comparison mode" value={mode} options={MODES}
          className="w-full max-w-[16rem] [&_button]:whitespace-nowrap"
          onChange={next => { setSelected(null); setMode(next); }} />
        <p className="num text-xs text-quiet wrap-anywhere">{catalog.embedding.model} · {catalog.embedding.dimensions} dimensions</p>
      </div>

      {mode === 'chunk' ? (
        anchorId ? (
          <div className="grid min-w-0 gap-3 md:grid-cols-2">
            <label className="flex min-w-0 flex-col gap-1.5 font-semibold">
              Anchor chunk
              <select className={`${PICKER} font-normal`} value={anchorId} onChange={event => { onAnchor(event.target.value); setSelected(null); }}>
                {chunks.map(chunk => <option key={chunk.id} value={chunk.id}>#{chunk.ordinal} · {chunk.heading}</option>)}
              </select>
            </label>
            <label className="flex min-w-0 flex-col gap-1.5 font-semibold">
              Compare with
              <select className={`${PICKER} font-normal`} value={pair?.id ?? ''} disabled={!neighbors.length}
                onChange={event => setSelected(event.target.value)}>
                {!neighbors.length && <option value="">Choose an indexed chunk</option>}
                {neighbors.map(hit => <option key={hit.id} value={hit.id}>{label(byId.get(hit.id))}</option>)}
              </select>
            </label>
          </div>
        ) : <p className="text-slate">This document has no indexed chunks. Choose another document or try a query.</p>
      ) : (
        <form className="flex min-w-0 flex-wrap items-end gap-2" onSubmit={event => {
          event.preventDefault();
          setSelected(null);
          setSubmitted(query.trim());
        }}>
          <label htmlFor="kb-embedding-query" className="flex min-w-0 flex-[1_1_11rem] flex-col gap-1.5 font-semibold">
            Test a query against the index
            <input id="kb-embedding-query" className={`${PICKER} font-normal`} type="search" maxLength={1000}
              placeholder="Are you open on Saturday?" value={query} onChange={event => setQuery(event.target.value)} />
          </label>
          <Button type="submit" icon={Search} className="!min-h-10 whitespace-nowrap !px-3" disabled={!query.trim()}>Find closest</Button>
        </form>
      )}

      {changed && <ErrorMessage message="The index changed. Reload the collection to use its latest vectors." onRetry={onRefresh} />}
      {comparison.error && <ErrorMessage message={comparison.error} onRetry={comparison.retry} />}
      {request && !comparison.data && !comparison.error && <p role="status" className="text-slate">Comparing embeddings…</p>}
      {pair && other && (
        <div aria-live="polite" className="grid min-w-0 gap-x-4 gap-y-2 rounded-lg border border-line bg-porcelain p-3 sm:grid-cols-[minmax(0,1fr)_auto]">
          <div className="min-w-0">
            <p className="text-xs font-medium text-quiet">{mode === 'query' ? 'Query match' : 'Selected comparison'}</p>
            {mode === 'query' && <p className="mt-0.5 text-xs text-slate wrap-anywhere">Query “{submitted}”</p>}
            <p className="mt-0.5 font-semibold wrap-anywhere">{label(other)}</p>
          </div>
          <dl className="flex flex-wrap items-center gap-x-4 gap-y-1">
            <div><dt className="text-xs text-quiet">Cosine similarity</dt><dd className="num font-semibold text-teal">{scoreText(pair.similarity)}</dd></div>
            <div><dt className="text-xs text-quiet">Cosine distance</dt><dd className="num font-semibold">{scoreText(pair.distance)}</dd></div>
          </dl>
        </div>
      )}

      <div className="grid min-w-0 items-start gap-4 xl:grid-cols-[minmax(0,1.05fr)_minmax(0,1fr)]">
        <EmbeddingMap chunks={catalog.chunks} source={source} anchor={baseId} selected={pair?.id}
          onSelect={neighbors.length ? setSelected : null} label={label} variance={catalog.embedding.projection_variance} />
        <section className="min-w-0" aria-label="Closest chunks">
          <h3 className="font-semibold">Closest chunks</h3>
          <p className="mt-0.5 text-xs leading-5 text-quiet">Cosine similarity uses the full vectors. A score of 1 means they point in the same direction.</p>
          {neighbors.length > 0 ? (
            <ol className="mt-2 divide-y divide-line border-y border-line">
              {neighbors.slice(0, 5).map(hit => (
                <li key={hit.id}>
                  <button type="button" onClick={() => setSelected(hit.id)} aria-pressed={hit.id === pair?.id}
                    className={`w-full min-w-0 rounded px-2 py-2 text-left active:scale-[.98] ${hit.id === pair?.id ? 'bg-teal-tint' : 'hover:bg-porcelain'}`}>
                    <span className="flex items-start gap-2">
                      <span className="min-w-0 flex-1 text-[13px] leading-5 font-medium wrap-anywhere">{label(byId.get(hit.id))}</span>
                      <span className="num shrink-0 text-xs leading-5 text-teal">{scoreText(hit.similarity)}</span>
                    </span>
                    <ScoreBar similarity={hit.similarity} />
                  </button>
                </li>
              ))}
            </ol>
          ) : !request ? <p className="mt-2 text-sm text-slate">Choose a chunk or submit a query to see matches.</p> :
            comparison.data && !changed && <p className="mt-2 text-sm text-slate">There are no other chunks to compare.</p>}
        </section>
      </div>

      {(anchorChunk || other) && (
        <details className="border-t border-line pt-3">
          <summary className="cursor-pointer rounded font-semibold">View compared text</summary>
          <div className="mt-2 grid min-w-0 gap-3 md:grid-cols-2">
            {anchorChunk && <ChunkText title="Anchor" text={anchorChunk.text} />}
            {other && <ChunkText title="Match" text={other.text} />}
          </div>
        </details>
      )}
      {comparison.data && !changed && (
        <details className="border-t border-line pt-3">
          <summary className="cursor-pointer rounded font-semibold">Embedding vector ({comparison.data.vector.length} values)</summary>
          <p className="mt-1 text-xs text-quiet">Values for the {mode === 'query' ? 'submitted query' : 'anchor chunk'}, rounded for display.</p>
          <pre className="num mt-2 max-h-44 overflow-y-auto rounded-lg bg-linen p-3 text-xs leading-5 whitespace-pre-wrap wrap-anywhere">[{comparison.data.vector.map(value => value.toFixed(5)).join(', ')}]</pre>
        </details>
      )}
    </div>
  );
}

function ScoreBar({ similarity }) {
  return (
    <span aria-hidden="true" className="relative mt-1.5 block h-1.5 rounded-full bg-line">
      <span className="absolute inset-y-0 left-1/2 w-px bg-edge" />
      <span className={`absolute inset-y-0 rounded-full ${similarity < 0 ? 'bg-edge' : 'bg-teal'}`}
        style={{ left: `${50 + Math.min(similarity, 0) * 50}%`, width: `${Math.abs(similarity) * 50}%` }} />
    </span>
  );
}

function EmbeddingMap({ chunks, source, anchor, selected, label, variance, onSelect }) {
  return (
    <figure className="min-w-0">
      <h3 className="font-semibold">Embedding map</h3>
      <p className="mt-0.5 text-xs leading-5 text-quiet">2D PCA · {Math.round(variance * 100)}% of vector variance</p>
      <div role="group" aria-label="2D projection of indexed chunks"
        className="relative mt-2 aspect-square w-full max-w-[25rem] rounded-lg border border-line bg-porcelain">
        <div aria-hidden="true" className="absolute inset-x-0 top-1/2 border-t border-dashed border-line" />
        <div aria-hidden="true" className="absolute inset-y-0 left-1/2 border-l border-dashed border-line" />
        <span aria-hidden="true" className="num absolute right-2 bottom-1 text-[10px] text-quiet">PC1</span>
        <span aria-hidden="true" className="num absolute top-1 left-2 text-[10px] text-quiet">PC2</span>
        {chunks.map(chunk => {
          const base = chunk.id === anchor;
          const match = chunk.id === selected;
          const current = chunk.source === source;
          const swatch = base ? 'size-3 bg-teal ring-2 ring-teal-tint' : match ? 'size-3 bg-local ring-2 ring-mist' :
            current ? 'size-2 bg-teal' : 'size-1.5 bg-edge';
          const placement = {
            left: `${chunk.point[0] * 100}%`,
            top: `${(1 - chunk.point[1]) * 100}%`,
            zIndex: base ? 4 : match ? 3 : current ? 2 : 1,
          };
          const style = 'absolute flex size-4 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full';
          return base || !onSelect ? (
            <span key={chunk.id} className={style} style={placement} title={label(chunk)} aria-hidden="true">
              <span className={`rounded-full ${swatch}`} />
            </span>
          ) : (
            <button key={chunk.id} type="button" className={`${style} hover:!z-[5] hover:bg-mist`} style={placement}
              title={label(chunk)} aria-label={label(chunk)} aria-pressed={match} tabIndex={-1} onClick={() => onSelect(chunk.id)}>
              <span className={`rounded-full ${swatch}`} />
            </button>
          );
        })}
      </div>
      <figcaption className="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-xs text-quiet">
        {anchor && <Legend color="bg-teal ring-2 ring-teal-tint" text="Anchor" />}
        {selected && <Legend color="bg-local" text="Match" />}
        <Legend color="bg-teal" text="This document" />
        <Legend color="bg-edge" text="Other documents" />
      </figcaption>
    </figure>
  );
}

function Legend({ color, text }) {
  return <span className="inline-flex items-center gap-1.5"><span className={`size-2 rounded-full ${color}`} aria-hidden="true" />{text}</span>;
}

function ChunkText({ title, text }) {
  return (
    <div className="min-w-0">
      <p className="mb-1 text-xs font-semibold text-quiet">{title}</p>
      <pre className="rounded-lg bg-linen p-2.5 font-mono text-xs leading-5 whitespace-pre-wrap wrap-anywhere">{text}</pre>
    </div>
  );
}
