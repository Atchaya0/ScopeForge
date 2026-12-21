import { useEffect, useRef, useState, type FormEvent } from 'react';
import { AlertCircle, ArrowDown, ArrowRight, ArrowUp, Check, ChevronDown, CircleHelp, ClipboardList, Copy, FileCheck2, FileText, ListChecks, LoaderCircle, Plus, ScanSearch, ShieldCheck, X } from 'lucide-react';
import { analyse, warmUp } from './api';
import type { Analysis, Question, Requirement, Section } from './types';

const examples = {
  Commerce: 'Build a modern e-commerce website quickly with a simple payment system.',
  'Booking website': 'Build a booking website using React with a budget of ₹50,000 and a deadline of January 15, 2027.',
  'Internal dashboard': 'Build a dashboard for our operations team to export weekly CSV reports. No login required. Maybe add automated email alerts later.',
};
const format = (sections: Section[]) => sections.map(s => '## ' + s.title + '\n\n' + s.text).join('\n\n');

export function App() {
  const [request, setRequest] = useState('');
  const [consent, setConsent] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<Analysis>();
  const [source, setSource] = useState('');
  const [draft, setDraft] = useState<Section[]>([]);
  const [questions, setQuestions] = useState<Question[]>([]);
  const [checked, setChecked] = useState<string[]>([]);
  const [selected, setSelected] = useState<Requirement>();
  const [decision, setDecision] = useState('');
  const [output, setOutput] = useState('Project brief');
  const [feedback, setFeedback] = useState('');
  const [guide, setGuide] = useState<'How it works'|'Privacy'>();
  const [retrying, setRetrying] = useState(false);
  const [service, setService] = useState<'starting'|'ready'|'offline'>('starting');
  const dialog = useRef<HTMLDialogElement>(null);
  const title = useRef<HTMLHeadingElement>(null);
  const sourceTitle = useRef<HTMLHeadingElement>(null);
  const draftEdited = !!result && format(draft) !== format(result.brief);
  const dirty = draftEdited || checked.length > 0 || (!!result && questions.some((q, i) => q.decision_id !== result.questions[i]?.decision_id));
  const length = Array.from(request).length;

  useEffect(() => {
    if (!dirty) return;
    const confirmExit = (event: BeforeUnloadEvent) => { event.preventDefault(); event.returnValue = ''; };
    window.addEventListener('beforeunload', confirmExit);
    return () => window.removeEventListener('beforeunload', confirmExit);
  }, [dirty]);
  useEffect(() => {
    let live = true;
    warmUp().then(ok => { if (live) setService(ok ? 'ready' : 'offline'); });
    return () => { live = false; };
  }, []);
  useEffect(() => {
    if (guide && !dialog.current?.open) dialog.current?.showModal();
  }, [guide]);
  useEffect(() => { if (result) title.current?.focus(); }, [result]);
  useEffect(() => {
    if (!feedback) return;
    const timer = window.setTimeout(() => setFeedback(''), 3500);
    return () => window.clearTimeout(timer);
  }, [feedback]);

  async function submit(event?: FormEvent) {
    event?.preventDefault();
    if (!consent || !request.trim() || length > 6000 || busy) return;
    if (dirty && !window.confirm('Replace this analysis and discard your session changes?')) return;
    setBusy(true);
    setError('');
    try {
      const response = await analyse(request, () => setRetrying(true));
      setSource(request);
      setDraft(response.brief);
      setQuestions(response.questions);
      setSelected(undefined);
      setDecision('');
      setChecked([]);
      setOutput('Project brief');
      setResult(response);
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : 'The analysis did not complete. Please retry.');
    } finally {
      setBusy(false);
      setRetrying(false);
    }
  }

  function reset() {
    if (dirty && !window.confirm('Discard your edits and start a new analysis?')) return;
    setResult(undefined);
    setRequest('');
    setSource('');
    setDraft([]);
    setQuestions([]);
    setChecked([]);
    setSelected(undefined);
    setDecision('');
    setConsent(false);
    setError('');
    setFeedback('');
    requestAnimationFrame(() => document.getElementById('request')?.focus());
  }

  async function copy(text: string, label: string) {
    try {
      await navigator.clipboard.writeText(text);
      setFeedback(label + ' copied');
    } catch {
      setFeedback('Clipboard access is unavailable. Select and copy the text manually.');
    }
  }

  function showEvidence(item: Requirement) {
    setSelected(item);
    requestAnimationFrame(() => {
      sourceTitle.current?.focus({preventScroll:true});
      document.querySelector('mark')?.scrollIntoView({block:'nearest'});
    });
  }

  function showDecision(id: string) {
    setDecision(id);
    requestAnimationFrame(() => {
      const row = document.getElementById('decision-' + id);
      row?.closest('details')?.setAttribute('open', '');
      row?.focus();
    });
  }

  function move(index: number, delta: number) {
    setQuestions(old => {
      const next = [...old];
      [next[index], next[index + delta]] = [next[index + delta], next[index]];
      return next;
    });
  }

  const codepoints = Array.from(source);
  const copyButton = (text: string, label: string) => <button className="button secondary small" onClick={() => copy(text, label)}><Copy size={15}/> Copy {label.toLowerCase()}</button>;
  const groups = result ? [
    {label:'Confirmed', style:'confirmed', items:result.confirmed},
    {label:'Unclear', style:'unclear', items:result.unclear},
    {label:'Exclusions', style:'missing', items:result.exclusions},
  ] : [];

  return <>
    <header className="top"><div className="bar">
      <div className="brand"><span className="brand-icon"><FileCheck2 size={23}/></span><span>BriefReady<small>by ScopeForge</small></span></div>
      <nav aria-label="Workspace">
        <button className="nav-button" onClick={() => setGuide('How it works')}><CircleHelp size={17}/> <span>How it works</span></button>
        <button className="nav-button" onClick={() => setGuide('Privacy')}><ShieldCheck size={17}/> <span>Privacy</span></button>
        <button className="button secondary small" disabled={busy} onClick={reset}><Plus size={16}/> New analysis</button>
      </nav>
    </div></header>

    <main>
    {!result ? <>
      <section className="intro">
        <p className="eyebrow"><span/> PROJECT DISCOVERY</p>
        <h1>Clarity before commitment.</h1>
        <p>Turn a client request into a reviewable project brief, with evidence for every confirmed requirement.</p>
      </section>
      <div className="entry-grid">
        <form className="panel input-card" onSubmit={submit}>
          <div className="section-title"><span className="tile"><FileText size={21}/></span><div><h2>Client request</h2><p>Paste an English-language software or website request.</p></div></div>
          <div className="input-toolbar"><label htmlFor="request">Original request</label><label className="example"><select aria-label="Load an example request" value="" disabled={busy} onChange={e => setRequest(examples[e.target.value as keyof typeof examples])}>
            <option value="" disabled>Load an example</option>{Object.keys(examples).map(name => <option key={name}>{name}</option>)}
          </select><ChevronDown size={13}/></label></div>
          <textarea id="request" placeholder="We need a booking website where customers can see available dates…" value={request} onChange={e => setRequest(e.target.value)} disabled={busy} aria-describedby="counter"/>
          <div className="counter" id="counter" aria-live="polite">{length.toLocaleString()} / 6,000 characters</div>
          <div className="privacy"><ShieldCheck size={19}/><div><strong>Review before sharing</strong><p>Remove confidential information and personal data. AI analysis sends the request to the configured provider, whose retention policies apply.</p></div></div>
          <label className="consent"><input type="checkbox" checked={consent} disabled={busy} onChange={e => setConsent(e.target.checked)}/> I agree to send this request to the configured AI provider for analysis.</label>
          <div className="actions"><button className="button primary" disabled={!request.trim() || !consent || length > 6000 || busy}>{busy ? <><LoaderCircle className="spin" size={18}/> {retrying ? 'Reconnecting and retrying…' : 'Analysing request…'}</> : <>Analyse request <ArrowRight size={18}/></>}</button></div>
          {service !== 'ready' && <p className="muted service-note" role="status">{service === 'starting' ? <><LoaderCircle className="spin" size={14}/> Connecting to the analysis service. Free hosting can take up to a minute to wake.</> : 'The analysis service did not respond. You can still try; if AI is unavailable, BriefReady switches to manual review.'}</p>}
          {error && <p className="error" role="alert">{error} <button type="button" className="link" onClick={() => submit()}>Retry</button></p>}
        </form>
        <aside className="panel overview">
          <h2>What you’ll get</h2>
          <div className="feature"><span className="tile"><ScanSearch size={20}/></span><div><h3>Evidence review</h3><p>Trace confirmed requirements and ambiguities back to the client’s words.</p></div></div>
          <div className="feature"><span className="tile"><ListChecks size={20}/></span><div><h3>Readiness breakdown</h3><p>See which decisions are settled and which could block the work.</p></div></div>
          <div className="feature"><span className="tile"><ClipboardList size={20}/></span><div><h3>A brief you can edit</h3><p>Leave with a draft, a confirmed checklist and ranked questions for your client.</p></div></div>
          <div className="aside-note"><ShieldCheck size={16}/> Drafts stay in this session.</div>
        </aside>
      </div>
    </> : <>
      <section className="review-heading"><p className="eyebrow"><span/> PROJECT REVIEW</p><h1 ref={title} tabIndex={-1}>{result.project_type}</h1><p>{result.mode === 'ai' ? 'AI-assisted analysis' : 'Manual review'} · {result.status}</p></section>
      {result.warnings.map(w => <div className="notice" key={w}><AlertCircle size={19}/><span>{w}</span>{result.mode==='manual' && <button className="link" disabled={busy} onClick={() => submit()}>{busy ? 'Retrying…' : 'Retry AI'}</button>}</div>)}
      {error && <p className="error" role="alert">{error}</p>}
      <div className="metrics">
        <div className="panel metric main-metric"><span>Readiness</span><strong>{result.readiness}<small> / 100</small></strong><em className={result.critical_blockers.length ? 'critical' : 'confirmed'}>{result.status}</em></div>
        {[['Confirmed',result.confirmed.length,'confirmed'],['Unclear',result.unclear.length,'unclear'],['Missing',result.missing.length,'missing']].map(([label,n,tone]) => <div className={'panel metric '+tone} key={label}><span>{label}</span><strong>{n}</strong></div>)}
      </div>
      <details className="panel breakdown" open>
        <summary>Readiness breakdown <span>{result.critical_blockers.length} critical blockers</span></summary>
        <p>Resolved decision weights divided by applicable weights. This score is a heuristic.</p>
        <div className="decision-grid">{result.breakdown.map(d => <div key={d.id} id={'decision-'+d.id} tabIndex={-1} className={decision===d.id ? 'decision selected' : 'decision'}><div><strong>{d.label}</strong> <span className={'badge '+(d.critical ? 'critical' : d.state === 'resolved' ? 'confirmed' : 'missing')}>{d.critical ? 'Critical blocker' : d.state}</span></div><small>{d.reason}</small><b>{d.points}/{d.weight} points</b></div>)}</div>
      </details>
      <div className="review-grid">
        <section className="panel source"><h2 ref={sourceTitle} tabIndex={-1}>Original request</h2><p className="muted">Source text · read only</p>
          <div className="source-text">{selected ? <>{codepoints.slice(0,selected.start).join('')}<mark>{codepoints.slice(selected.start,selected.end).join('')}</mark>{codepoints.slice(selected.end).join('')}</> : source}</div>
          {selected ? <div className="evidence"><strong>Selected evidence</strong><blockquote>{selected.quote}</blockquote><p>{selected.reason}</p></div> : <p className="muted">Select a requirement to highlight its source evidence.</p>}
        </section>
        <section className="panel requirements"><h2>Evidence review</h2>
          {groups.map(group => <div className="requirement-group" key={group.label}><h3><span className={'badge '+group.style}>{group.label}</span> {group.items.length}</h3>
            {group.items.length === 0 && <p className="muted">No {group.label.toLowerCase()} items.</p>}
            {group.items.map(item => <div className="requirement" key={item.id}><button className={selected?.id === item.id ? 'item selected' : 'item'} onClick={() => showEvidence(item)} aria-pressed={selected?.id===item.id}><strong>{item.title}</strong><span>{item.quote}</span></button>{group.style==='unclear' && <p>{item.reason} <button className="link" onClick={() => showDecision(item.decision_id)}>{item.impact} impact</button><br/>{item.question}</p>}</div>)}
          </div>)}
          <div className="requirement-group"><h3><span className="badge missing">Missing</span> {result.missing.length}</h3>{result.missing.map(item => <button className="item" key={item.id} onClick={() => showDecision(item.id)}>{item.label}<span>{item.reason}</span></button>)}</div>
        </section>
      </div>

      <section className="panel outputs">
        <div className="output-header"><h2>Review outputs</h2><div className="switcher" aria-label="Review output">{['Project brief','Checklist','Client questions'].map(name => <button key={name} aria-pressed={output===name} onClick={() => setOutput(name)}>{name}</button>)}</div></div>
        {output==='Project brief' && <div className="output-body">
          <div className="output-actions"><span className={'badge '+(draftEdited ? 'unclear' : 'missing')}>{draftEdited ? 'User-edited draft' : 'Generated draft'}</span>
            {draftEdited && <button className="link" onClick={() => { if (window.confirm('Discard your edits and restore the generated draft?')) setDraft(result.brief); }}>Restore generated draft</button>}
            {copyButton(format(draft),'Brief')}</div>
          {draft.map((section,i) => <div className="edit-section" key={section.title}>
            <div><label htmlFor={'section-'+i}>{section.title}</label>{section.text !== result.brief[i].text && <span className="badge unclear">Edited</span>}{copyButton(section.text,'Section')}</div>
            {section.title === 'Original client request' ? <p className="source-text">{source}</p> : <textarea id={'section-'+i} rows={Math.min(9,Math.max(2,section.text.split('\n').length))} value={section.text} onChange={e => setDraft(old => old.map((s,j) => j===i ? {...s,text:e.target.value} : s))}/>}
          </div>)}
        </div>}
        {output==='Checklist' && <div className="output-body">
          <div className="output-actions"><strong>{checked.length} of {result.deliverables.length} complete</strong>{copyButton(result.deliverables.map(item => (checked.includes(item.id) ? '[x] ' : '[ ] ')+item.claim).join('\n'),'Checklist')}</div>
          {result.deliverables.length ? <progress aria-label="Checklist progress" value={checked.length} max={result.deliverables.length}/> : <p className="muted">No deliverables have verified evidence.</p>}
          {result.deliverables.map(item => <div className="check-row" key={item.id}><label><input type="checkbox" checked={checked.includes(item.id)} onChange={e => setChecked(old => e.target.checked ? [...old,item.id] : old.filter(id => id!==item.id))}/> {item.claim}</label><button className="link" onClick={() => showEvidence(item)}>View evidence</button></div>)}
          <h3>Confirmed exclusions</h3>{result.exclusions.length ? result.exclusions.map(item => <div className="check-row" key={item.id}>{item.claim}<button className="link" onClick={() => showEvidence(item)}>View evidence</button></div>) : <p className="muted">None verified.</p>}
        </div>}
        {output==='Client questions' && <div className="output-body"><div className="output-actions"><span className="muted">Priorities reflect heuristic impact ratings.</span>{copyButton(questions.map((q,i) => (i+1)+'. '+q.text).join('\n'),'Questions')}</div>
          {!questions.length && <p className="muted">No unresolved decisions were identified.</p>}
          {questions.map((q,i) => <article className="question" key={q.decision_id}><div><span className={'badge '+(q.critical?'critical':'unclear')}>{q.critical ? 'Critical · ' : ''}{q.level} · {q.priority}/16</span><h3>{q.text}</h3><p>{q.reason} ({q.impacts.join(' / ')})</p><button className="link" onClick={() => showDecision(q.decision_id)}>View decision</button></div>
            <div className="question-actions"><button className="icon-button" aria-label={'Move question '+(i+1)+' up'} disabled={!i} onClick={() => move(i,-1)}><ArrowUp size={17}/></button><button className="icon-button" aria-label={'Move question '+(i+1)+' down'} disabled={i===questions.length-1} onClick={() => move(i,1)}><ArrowDown size={17}/></button><button className="icon-button" aria-label={'Copy question '+(i+1)} onClick={() => copy(q.text,'Question')}><Copy size={17}/></button></div>
          </article>)}
        </div>}
      </section>
    </>}
    </main>
    <footer><strong>BriefReady</strong><span>Clarity before commitment.</span></footer>
    <div role="status" className={feedback ? 'toast' : 'sr-only'}>{feedback && <><Check size={17}/>{feedback}</>}</div>
    <dialog ref={dialog} onClose={() => setGuide(undefined)} aria-labelledby="dialog-title">
      <div className="dialog-top"><h2 id="dialog-title">{guide}</h2><button className="icon-button" onClick={() => dialog.current?.close()} aria-label="Close"><X size={20}/></button></div>
      {guide==='Privacy' ? <p>Remove confidential information and personal data before analysing. The app keeps your active session in memory. With consent, the configured provider receives your request for extraction and evidence verification. Review the <a href="https://console.groq.com/docs/your-data" target="_blank" rel="noreferrer">Groq data policy</a> or <a href="https://ai.google.dev/gemini-api/terms" target="_blank" rel="noreferrer">Gemini API terms</a> for provider handling.</p> : <ol><li>Paste the client’s original request and accept the privacy notice.</li><li>Inspect evidence and review which decisions are still open.</li><li>Edit the draft and copy the materials you want to share.</li></ol>}
    </dialog>
  </>;
}
