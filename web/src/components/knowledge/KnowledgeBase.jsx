import { useEffect, useState } from 'react';
import { Check, ChevronDown, FileText, Layers, Menu, MessageCircle, Network, Save } from 'lucide-react';
import { fetchKnowledge, knowledgeUrl, useKnowledgeGet } from '../../lib/knowledge.js';
import { Button, IconButton } from '../ui.jsx';
import { Embeddings } from './Embeddings.jsx';
import { ErrorMessage, PICKER } from './parts.jsx';

const LIBRARIES = [['receptionist', 'Receptionist']];   // more collections can be added here
const TABS = [['document', 'Document', FileText], ['chunks', 'Chunks', Layers], ['embeddings', 'Embeddings', Network]];
const count = (n, item) => `${n} ${item}${n === 1 ? '' : 's'}`;
const DOCUMENT_LIMIT = 100_000;

export default function KnowledgeBase({ narrow, onMenu, onChat, live }) {
  const [corpus, setCorpus] = useState('receptionist');
  const [source, setSource] = useState(null);
  const [tab, setTab] = useState('document');
  const [anchor, setAnchor] = useState(null);
  const [refresh, setRefresh] = useState(0);
  const [fileRefresh, setFileRefresh] = useState(0);
  const [drafts, setDrafts] = useState({});
  const [saveState, setSaveState] = useState({});
  const [saving, setSaving] = useState(false);
  const catalog = useKnowledgeGet(live ? knowledgeUrl(corpus) : null, refresh);
  const docs = catalog.data?.documents ?? [];
  const doc = docs.find(file => file.name === source) ?? docs[0];
  const docKey = doc ? `${corpus}/${doc.name}` : null;
  const docUrl = doc?.editable ? knowledgeUrl(corpus, 'document', { name: doc.name }) : null;
  const file = useKnowledgeGet(docUrl, fileRefresh);
  const docChunks = catalog.data?.chunks.filter(chunk => chunk.source === doc?.name) ?? [];
  const hasDrafts = Object.keys(drafts).length > 0;

  useEffect(() => {
    if (!hasDrafts) return;
    const askBeforeLeaving = event => { event.preventDefault(); event.returnValue = true; };
    window.addEventListener('beforeunload', askBeforeLeaving);
    return () => window.removeEventListener('beforeunload', askBeforeLeaving);
  }, [hasDrafts]);

  function chooseDocument(name) {
    setSource(name);
    setAnchor(null);
  }

  function chooseCorpus(id) {
    setCorpus(id);
    chooseDocument(null);
    setTab('document');
  }

  function clearDraft(key) {
    setDrafts(previous => {
      const next = { ...previous };
      delete next[key];
      return next;
    });
  }

  function edit(text) {
    setSaveState({});
    const revision = drafts[docKey]?.revision ?? file.data.revision;
    if (text === file.data.text && revision === file.data.revision) clearDraft(docKey);
    else setDrafts(previous => ({ ...previous, [docKey]: { text, revision } }));
  }

  async function save(event) {
    event.preventDefault();
    const draft = drafts[docKey];
    if (!draft?.text.trim() || saving) return;
    setSaving(true);
    setSaveState({});
    try {
      const result = await fetchKnowledge(docUrl, { method: 'PUT', body: draft });
      clearDraft(docKey);
      setSaveState({ key: docKey, success: `Saved and indexed ${count(result.chunks, 'chunk')}.` });
      setRefresh(n => n + 1);
      setFileRefresh(n => n + 1);
    } catch (error) {
      setSaveState({ key: docKey, error: error.message });
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <header className="flex min-h-16 shrink-0 items-center gap-2 border-b border-line px-2 sm:px-6">
        {narrow && <IconButton icon={Menu} label="Open navigation" onClick={onMenu} />}
        <h1 className="min-w-0 flex-1 text-base font-semibold">Knowledge Base</h1>
        <Button icon={MessageCircle} onClick={onChat} className="!min-h-9 max-sm:hidden">Back to chat</Button>
      </header>
      <div className="min-h-0 flex-1 overflow-y-auto">
        <div className="mx-auto max-w-[1360px] px-4 py-5 sm:px-6 sm:py-7">
          {!live ? <p className="text-slate">Start DentAi with its Python API to access the Knowledge Base.</p> : (
            <>
              <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
                {LIBRARIES.length > 1 ? <div role="group" aria-label="RAG collection" className="inline-flex gap-1 rounded-xl bg-sand p-1">
                  {LIBRARIES.map(([id, label]) => (
                    <button key={id} type="button" onClick={() => chooseCorpus(id)} disabled={saving} aria-pressed={corpus === id}
                      className={`touch min-h-9 whitespace-nowrap rounded-lg px-3 font-semibold active:scale-[.98] disabled:opacity-50 ${corpus === id ? 'bg-white shadow-xs' : 'text-slate hover:bg-linen hover:text-navy'}`}>
                      {label}
                    </button>
                  ))}
                </div> : <span />}
                {catalog.data && <p className="num text-xs text-quiet">{count(docs.length, 'document')} · {count(catalog.data.chunks.length, 'chunk')}</p>}
              </div>
              {catalog.error ? <ErrorMessage message={catalog.error} onRetry={() => setRefresh(n => n + 1)} /> :
                !catalog.data ? <p role="status" className="py-4 text-slate">Loading the indexed collection…</p> :
                  !doc ? <p className="py-4 text-slate">This collection has no documents.</p> : (
                    <div className="grid items-start gap-4 lg:grid-cols-[minmax(11rem,15rem)_minmax(0,1fr)]">
                      <div className="min-w-0 lg:hidden">
                        <label htmlFor="kb-source" className="mb-1.5 block font-semibold">Document</label>
                        <select id="kb-source" className={PICKER} value={doc.name} onChange={event => chooseDocument(event.target.value)} disabled={saving}>
                          {docs.map(item => <option key={item.name} value={item.name}>{item.title}</option>)}
                        </select>
                      </div>
                      <nav className="hidden min-w-0 rounded-xl border border-line bg-white p-2 lg:block" aria-label="Knowledge Base documents">
                        <p className="px-2 pt-1.5 pb-2 font-semibold">Documents</p>
                        {docs.map(item => (
                          <button key={item.name} type="button" aria-current={item.name === doc.name ? 'true' : undefined}
                            title={item.name} onClick={() => chooseDocument(item.name)} disabled={saving}
                            className={`touch mb-0.5 flex min-h-11 w-full min-w-0 items-center gap-2.5 rounded-lg px-2 text-left active:scale-[.98] disabled:opacity-50 ${item.name === doc.name ? 'bg-teal-tint text-teal' : 'text-slate hover:bg-linen'}`}>
                            <FileText size={16} aria-hidden="true" className="shrink-0" />
                            <span className="min-w-0 flex-1 truncate font-medium">{item.title}</span>
                            <span className="num text-xs text-quiet" title={count(item.chunks, 'chunk')}>{item.chunks}</span>
                          </button>
                        ))}
                      </nav>
                      <section className="min-w-0 rounded-xl border border-line bg-white" aria-labelledby="kb-document-title">
                        <header className="border-b border-line px-3 pt-4 sm:px-5 sm:pt-5">
                          <h2 id="kb-document-title" className="text-xl font-semibold tracking-tight wrap-anywhere">{doc.title}</h2>
                          <p className="num mt-1 text-xs text-quiet wrap-anywhere">{doc.name}</p>
                          <div role="group" aria-label="Document view" className="mt-3 flex max-w-full gap-0.5 sm:gap-2">
                            {TABS.map(([id, label, Icon]) => (
                              <button key={id} type="button" onClick={() => setTab(id)} aria-pressed={tab === id}
                                className={`touch -mb-px flex min-h-11 min-w-0 items-center gap-1.5 border-b-2 px-2 text-sm whitespace-nowrap active:scale-[.98] sm:px-3 ${tab === id ? 'border-teal font-semibold text-teal' : 'border-transparent text-slate hover:bg-linen hover:text-navy'}`}>
                                <Icon size={16} aria-hidden="true" className="hidden shrink-0 sm:block" />{label}
                              </button>
                            ))}
                          </div>
                        </header>
                        <div className="min-w-0 p-3 sm:p-5">
                          {tab === 'document' && (
                            <MarkdownEditor key={docKey} file={file} draft={drafts[docKey]} saving={saving}
                              onChange={edit} onSave={save} status={saveState.key === docKey ? saveState : {}}
                              onRetry={() => setFileRefresh(n => n + 1)}
                              onReload={() => { clearDraft(docKey); setSaveState({}); setFileRefresh(n => n + 1); }} />
                          )}
                          {tab === 'chunks' && <Chunks key={docKey} chunks={docChunks} onInspect={id => { setAnchor(id); setTab('embeddings'); }} />}
                          {tab === 'embeddings' && <Embeddings key={docKey} corpus={corpus} catalog={catalog.data}
                            source={doc.name} chunks={docChunks} anchor={anchor} onAnchor={setAnchor} onRefresh={() => setRefresh(n => n + 1)} />}
                        </div>
                      </section>
                    </div>
                  )}
            </>
          )}
        </div>
      </div>
    </>
  );
}

function MarkdownEditor({ file, draft, saving, status, onChange, onSave, onReload, onRetry }) {
  if (file.error) return <ErrorMessage message={file.error} onRetry={onRetry} />;
  if (!file.data) return <p role="status" className="text-slate">Loading the document…</p>;
  const value = draft?.text ?? file.data.text;
  return (
    <form className="flex min-w-0 flex-col gap-3" onSubmit={onSave} aria-busy={saving}>
      <label htmlFor="kb-markdown" className="font-semibold">Source Markdown</label>
      <textarea id="kb-markdown" value={value} onChange={event => onChange(event.target.value)}
        readOnly={saving} maxLength={DOCUMENT_LIMIT} spellCheck={false} aria-describedby="kb-save-status" aria-invalid={!!status.error}
        className={`num min-h-72 w-full min-w-0 resize-y rounded-lg border bg-porcelain p-3 text-[13px] leading-6 ${status.error ? 'border-amber' : 'border-edge hover:border-navy'}`} />
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p id="kb-save-status" role="status" className={`flex min-w-0 items-center gap-1.5 text-sm ${status.success ? 'text-teal' : 'text-slate'}`}>
          {status.success && <Check size={16} aria-hidden="true" className="shrink-0" />}
          {saving ? 'Updating the search index…' : status.success ?? (draft ? 'Unsaved changes' : 'Saving updates the search index.')}
        </p>
        <div className="flex flex-wrap items-center gap-2">
          {draft && <Button className="!min-h-10 whitespace-nowrap !px-3" onClick={onReload} disabled={saving}>Discard draft</Button>}
          <Button type="submit" variant="primary" icon={Save} className="!min-h-10 whitespace-nowrap !px-3"
            disabled={!draft || !value.trim() || saving}>Save &amp; reindex</Button>
        </div>
      </div>
      {status.error && <ErrorMessage message={status.error} />}
    </form>
  );
}

function Chunks({ chunks, onInspect }) {
  if (!chunks.length) return <p className="text-slate">This document has no indexed chunks.</p>;
  return (
    <ol className="divide-y divide-line border-y border-line">
      {chunks.map((chunk, index) => (
        <li key={chunk.id}>
          <details open={index === 0} className="group">
            <summary className="flex min-w-0 cursor-pointer list-none items-center gap-2 rounded-md py-3 hover:bg-porcelain [&::-webkit-details-marker]:hidden">
              <ChevronDown size={16} aria-hidden="true" className="shrink-0 text-quiet group-open:rotate-180" />
              <span className="num shrink-0 text-xs text-quiet">#{chunk.ordinal}</span>
              <span className="min-w-0 flex-1 font-semibold wrap-anywhere">{chunk.heading || 'Untitled passage'}</span>
              <span className="num shrink-0 text-xs text-quiet max-sm:hidden">{count(chunk.text.length, 'character')}</span>
            </summary>
            <div className="flex min-w-0 flex-col items-start gap-2 pb-3">
              <pre className="w-full rounded-lg bg-linen p-3 font-mono text-xs leading-5 whitespace-pre-wrap wrap-anywhere">{chunk.text}</pre>
              <Button icon={Network} className="!min-h-9 !px-3" onClick={() => onInspect(chunk.id)}>Inspect embedding</Button>
            </div>
          </details>
        </li>
      ))}
    </ol>
  );
}
