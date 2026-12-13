import { useEffect, useRef, useState } from 'react'
import {
  Activity, ArrowRight, BarChart3, BrainCircuit, Check, CheckCircle2,
  ChevronDown, CircleAlert, ClipboardCopy, Clock3, FileCheck2, FileText,
  Gauge, History, LockKeyhole, Menu, MessageCircle, Play, RotateCcw,
  Send, ShieldCheck, Sparkles, Square, Truck, X, Settings2, Search, Copy
} from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

type Dataset = { id: string; label: string; opening_question: string; questions: number }
type Question = { id: string; at: string; opening: boolean }
type Decision = { agreement: any; price: any; approval: any; followup: any; next: any }
type Payload = { question: { id: string; at: string }; authorized: boolean; decision: Decision; detail?: any; evidence?: any[] }
type Message = { role: 'user' | 'assistant'; text: string; refs?: string[] }
type Nav = 'Overview' | 'AI Assistant' | 'Evidence' | 'Decision History' | 'Scenario Analysis' | 'System Performance' | 'Security & Access' | 'Settings'

const navigation: { label: Nav; icon: LucideIcon }[] = [
  { label: 'Overview', icon: Gauge }, { label: 'AI Assistant', icon: MessageCircle },
  { label: 'Evidence', icon: FileText }, { label: 'Decision History', icon: History },
  { label: 'Scenario Analysis', icon: Activity }, { label: 'System Performance', icon: BarChart3 },
  { label: 'Security & Access', icon: ShieldCheck }, { label: 'Settings', icon: Settings2 }
]
const simulations = [
  ['new_quote_revision', 'Supplier revises the quotation'], ['withdraw_quote', 'Supplier withdraws the quotation'],
  ['finance_approval', 'Finance approves this price'], ['vp_pause', 'Supplier contact is paused'],
  ['accepted_handoff', 'Responsibility is transferred'], ['valid_delivery', 'Booking confirmation arrives'],
  ['access_revocation', 'Viewer access is revoked'], ['duplicate_replay', 'An event is received twice']
]

async function get<T>(path: string): Promise<T> {
  const response = await fetch(path, { credentials: 'same-origin' })
  if (!response.ok) throw new Error((await response.json().catch(() => ({}))).detail || 'Request failed')
  return response.json()
}
async function post<T>(path: string, body: object): Promise<T> {
  const response = await fetch(path, { method: 'POST', credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
  if (!response.ok) throw new Error((await response.json().catch(() => ({}))).detail || 'Request failed')
  return response.json()
}
const inr = (value: number | undefined) => value === undefined ? '—' : '₹' + value.toLocaleString('en-IN')
const stamp = (value: string | undefined) => value ? new Date(value).toLocaleString('en-IN', {
  day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit', hour12: true, timeZone: 'Asia/Kolkata'
}) + ' IST' : '—'
const title = (value: string | undefined) => (value || '—').replace(/_/g, ' ')
function Pill({ label, tone = 'neutral' }: { label: string; tone?: 'good' | 'warn' | 'bad' | 'neutral' }) {
  return <span className={'pill ' + tone}><span className="pill-dot" />{label}</span>
}
function Card({ children, className = '' }: { children: React.ReactNode; className?: string }) {
  return <section className={'card ' + className}>{children}</section>
}
function Metric({ label, value, hint, icon: Icon }: { label: string; value: string; hint?: string; icon: LucideIcon }) {
  return <Card className="metric"><div className="metric-top"><span>{label}</span><Icon size={18} /></div>
    <strong>{value}</strong>{hint && <small>{hint}</small>}</Card>
}
function KeyValue({ label, value }: { label: string; value: React.ReactNode }) {
  return <div className="key-value"><span>{label}</span><strong>{value || '—'}</strong></div>
}

export default function App() {
  const [nav, setNav] = useState<Nav>('Overview')
  const [datasets, setDatasets] = useState<Dataset[]>([])
  const [dataset, setDataset] = useState('pilot')
  const [questions, setQuestions] = useState<Question[]>([])
  const [question, setQuestion] = useState('')
  const [current, setCurrent] = useState<Payload | null>(null)
  const [previous, setPrevious] = useState<Payload | null>(null)
  const [timeline, setTimeline] = useState<{ id: string; at: string; title: string }[]>([])
  const [playing, setPlaying] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [chatInput, setChatInput] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const [prose, setProse] = useState<{ source: string; explanation: string; verified: string } | null>(null)
  const [aiStatus, setAiStatus] = useState<any>(null)
  const [metrics, setMetrics] = useState<any>(null)
  const [security, setSecurity] = useState<any>(null)
  const [simulation, setSimulation] = useState<any>(null)
  const [copied, setCopied] = useState(false)
  const [mobileMenu, setMobileMenu] = useState(false)
  const [selectedEvidence, setSelectedEvidence] = useState<any>(null)
  const [evidenceFilter, setEvidenceFilter] = useState('all')
  const [contractSearch, setContractSearch] = useState('')
  const [theme, setTheme] = useState(() => localStorage.getItem('chief-theme') || 'light')
  const [health, setHealth] = useState<'checking' | 'ok' | 'error'>('checking')
  const requestNo = useRef(0)

  useEffect(() => { get<Dataset[]>('/api/datasets').then(setDatasets).catch(e => setError(e.message)) }, [])
  useEffect(() => {
    setQuestion(''); setCurrent(null); setPrevious(null); setTimeline([]); setMessages([]); setProse(null); setSimulation(null)
    get<Question[]>('/api/questions?dataset=' + dataset).then(rows => {
      setQuestions(rows)
      setQuestion(rows.find(q => q.opening)?.id || rows[0]?.id || '')
    }).catch(e => setError(e.message))
  }, [dataset])
  useEffect(() => {
    if (!question) return
    const seq = ++requestNo.current
    setBusy(true); setError(''); setProse(null); setSecurity(null); setMessages([]); setSimulation(null); setSelectedEvidence(null); setCurrent(null)
    Promise.all([
      post<Payload>('/api/decision', { dataset, question }),
      get<{ id: string; at: string; title: string }[]>('/api/timeline?dataset=' + dataset + '&question=' + question)
    ]).then(([payload, points]) => { if (seq === requestNo.current) { setCurrent(payload); setTimeline(points) } })
      .catch(e => { if (seq === requestNo.current) { setError(e.message); setCurrent(null) } })
      .finally(() => { if (seq === requestNo.current) setBusy(false) })
  }, [dataset, question])
  useEffect(() => {
    if (!playing || timeline.length < 2) return
    const timer = window.setInterval(() => {
      const index = timeline.findIndex(point => point.id === question)
      if (index < 0 || index >= timeline.length - 1) { setPlaying(false); return }
      setPrevious(current); setQuestion(timeline[index + 1].id)
    }, 2200)
    return () => window.clearInterval(timer)
  }, [playing, timeline, question, current])
  useEffect(() => { if (nav === 'System Performance') get<any>('/api/benchmarks').then(setMetrics).catch(e => setError(e.message)) }, [nav])
  useEffect(() => { if (['AI Assistant', 'System Performance', 'Settings'].includes(nav)) get<any>('/api/ai/status').then(setAiStatus).catch(() => {}) }, [nav])
  useEffect(() => { document.documentElement.dataset.theme = theme; localStorage.setItem('chief-theme', theme) }, [theme])
  useEffect(() => { get<{status:string}>('/api/health').then(x => setHealth(x.status === 'ok' ? 'ok' : 'error')).catch(() => setHealth('error')) }, [])

  const d = current?.decision
  const detail = current?.detail
  const authorized = current?.authorized
  const selectedQuestion = questions.find(q => q.id === question)
  const selectPoint = (id: string) => { setPlaying(false); setPrevious(current); setQuestion(id) }
  const showEvidence = (id?: string) => { setNav('Evidence'); setSelectedEvidence(current?.evidence?.find(item => item.id === id) || null) }
  const runSimulation = async (event: string) => {
    if (!question) return
    setBusy(true); setError('')
    try {
      const result = await post<any>('/api/simulation', { dataset, question, event })
      setSimulation(result); setPrevious(result.before); setCurrent(result.after); setProse(null)
    } catch (e) { setError((e as Error).message) } finally { setBusy(false) }
  }
  const resetSimulation = async () => {
    setBusy(true); setError('')
    try { await post('/api/simulation/reset', {}); setSimulation(null); setPrevious(null)
      setCurrent(await post<Payload>('/api/decision', { dataset, question }))
    } catch (e) { setError((e as Error).message) } finally { setBusy(false) }
  }
  const ask = async (message = chatInput) => {
    const text = message.trim(); if (!text || !question) return
    setMessages(m => [...m, { role: 'user', text }]); setChatInput(''); setBusy(true)
    try { const answer = await post<any>('/api/chat', { dataset, question, message: text })
      setMessages(m => [...m, { role: 'assistant', text: answer.text, refs: answer.evidence_ids }])
    } catch (e) { setError((e as Error).message) } finally { setBusy(false) }
  }
  const explain = async () => {
    setBusy(true); setError('')
    try { setProse(await post<any>('/api/explain', { dataset, question }));
      setAiStatus(await get('/api/ai/status'))
    } catch (e) { setError((e as Error).message) } finally { setBusy(false) }
  }
  const copyDraft = async () => { if (detail?.supplier_draft) await copyAnswer(detail.supplier_draft) }
  const runSecurity = async () => { setBusy(true); try { setSecurity(await get(
    '/api/security/demo?dataset=' + dataset + '&question=' + question)) }
    catch (e) { setError((e as Error).message) } finally { setBusy(false) } }
  const copyAnswer = async (value: string) => { try { await navigator.clipboard.writeText(value); setCopied(true); window.setTimeout(() => setCopied(false), 2000) } catch { setError('Clipboard access is unavailable in this browser.') } }

  const changes = previous?.authorized && current?.authorized ? [
    ['Quotation', 'Earlier eligible revision', 'Updated eligible revision'],
    ['Annual cost', inr(previous.decision.price.annual), inr(d?.price.annual)],
    ['Price clearance', String(previous.decision.approval.cleared), String(d?.approval.cleared)],
    ['Owner', previous.detail?.owner_name || 'Earlier owner', detail?.owner_name || 'Current owner'],
    ['Receipt', previous.decision.followup.receipt ? 'Verified delivery' : 'None', d?.followup.receipt ? 'Verified delivery' : 'None'],
    ['Action', title(previous.decision.next.action), title(d?.next.action)],
    ['Reminder', title(previous.decision.next.reminder), title(d?.next.reminder)]
  ].filter(([name, before, after]) => name === 'Quotation' ? previous.decision.price.quote !== d?.price.quote : before !== after) : []

  return <div className="app-shell">
    <aside className={'sidebar ' + (mobileMenu ? 'open' : '')}>
      <div className="brand"><div className="brand-mark"><BrainCircuit size={26} strokeWidth={1.8} /></div>
        <div><strong>CHIEF</strong><small>Enterprise Decision Intelligence</small></div>
        <button className="mobile-close" onClick={() => setMobileMenu(false)} aria-label="Close menu"><X size={18} /></button></div>
      <div className="sidebar-label">Workspace</div>
      <nav>{navigation.map((item, index) => <div key={item.label}>{index === 5 && <div className="sidebar-label admin-label">Administration</div>}<button className={'nav-item ' + (nav === item.label ? 'active' : '')}
        onClick={() => { setNav(item.label); setMobileMenu(false) }}><item.icon size={18} />{item.label}
        {nav === item.label && <span className="nav-indicator" />}</button></div>)}</nav>
      <div className="sidebar-bottom"><div className="secure-chip"><LockKeyhole size={14} /> Read-only sample workspace</div>
        <p>Clarity in every decision. Scenario actions are simulated.</p></div>
    </aside>
    <main className="main">
      <header className="topbar"><button className="menu-button" onClick={() => setMobileMenu(true)} aria-label="Open menu"><Menu size={20} /></button>
        <div className="breadcrumb">Workspace <span>/</span> <strong>{nav}</strong></div>
        <div className="topbar-right"><span className="live-dot" /> {health === 'ok' ? 'System operational' : health === 'checking' ? 'Checking system' : 'System unavailable'} <span className="top-divider" /> <ShieldCheck size={17} /> Read-only sample</div>
      </header>
      <div className="content">
        <div className="page-heading"><div><div className="eyebrow">Procurement / Fleet Services</div>
          <h1>{nav === 'Overview' ? 'Pune Employee Transport — Fleet Renewal' : nav}</h1>
          <p>{nav === 'Overview' ? 'A verified view of the contract, capacity reservation, and price decision.' : 'Pune Employee Transport · ' + stamp(selectedQuestion?.at)}</p></div>
          <span className="sample-label">Sample environment</span></div>

        <div className="selector-bar"><div className="selector-field"><label>Environment</label><div className="select-wrap"><select value={dataset}
          onChange={e => setDataset(e.target.value)}>{datasets.map(item => <option key={item.id} value={item.id}>{item.label}</option>)}</select><ChevronDown size={15} /></div></div>
          <div className="selector-field grow"><label>Contract and review time</label><div className="contract-search"><Search size={15} /><input aria-label="Search contracts" placeholder="Search contracts" value={contractSearch} onChange={e => setContractSearch(e.target.value)} /></div><div className="select-wrap"><select value={question}
            onChange={e => { setPrevious(null); setQuestion(e.target.value) }}>{questions.map(item => <option key={item.id} value={item.id}>
              {item.opening ? 'Pune Fleet Contract · ' : 'Review · '}{stamp(item.at)}</option>)}</select><ChevronDown size={15} /></div>{contractSearch && !'Pune Employee Transport Fleet Renewal'.toLowerCase().includes(contractSearch.toLowerCase()) && <small className="search-empty">No other contracts in this sample workspace.</small>}</div>
          <div className="selector-meta"><Clock3 size={17} /><span>Review time<br /><strong>{stamp(selectedQuestion?.at)}</strong></span></div></div>
        {error && <div className="error"><CircleAlert size={18} />{error}<button onClick={() => setError('')}><X size={16} /></button></div>}
        {busy && <div className="loading-line" />}
        {current && !authorized && <Card className="denied"><LockKeyhole size={26} /><h2>Access unavailable</h2><p>The selected viewer has no current grant for this question. All five decision groups are null, and no private evidence is returned.</p><button className="button secondary" onClick={resetSimulation}><RotateCcw size={16} /> Reset simulation</button></Card>}
        {authorized && d && nav === 'Overview' && <>
          <div className="hero-grid"><Card className="hero-card"><div className="hero-kicker"><Truck size={18} /> RESERVATION STATUS</div>
            <div className="hero-status"><span className={'status-icon ' + (d.followup.receipt ? 'success' : 'pending')}>
              {d.followup.receipt ? <CheckCircle2 size={28} /> : <Clock3 size={28} />}</span>
              <div><h2>{d.followup.receipt ? 'Capacity reserved' : d.followup.state === 'expired' ? 'Booking window expired' : 'Reservation unverified'}</h2>
                <p>{d.followup.receipt ? 'A qualifying delivery to the agreement desk was verified.' : 'No qualifying delivery to the agreement desk by this snapshot.'}</p></div></div>
            <div className="hero-footer"><Pill label={title(d.followup.state)} tone={d.followup.receipt ? 'good' : d.followup.state === 'expired' ? 'bad' : 'warn'} />
              <span>Cutoff {stamp(d.agreement.cutoff)}</span></div></Card>
            <Card className="action-card"><div className="section-kicker">RECOMMENDED NEXT ACTION</div><h2>{title(d.next.action)}</h2>
              <p>{d.next.action === 'closed' ? 'Capacity evidence is complete. Price remains a separate decision.' :
                d.next.action === 'request_hold' ? 'Prepare a capacity-only hold request for human review.' :
                d.next.action === 'review_price' ? 'Review the approved quotation while the reservation remains open.' :
                d.next.action === 'pause_contact' ? 'Resolve the VP pause internally before contacting the supplier.' :
                'Escalate the missed supplier window internally.'}</p>
              <button className="text-link" onClick={() => showEvidence()}>Inspect supporting evidence <ArrowRight size={15} /></button></Card></div>
          <div className="metrics-grid"><Metric label="CURRENT OWNER" value={detail.owner_name || d.followup.owner} hint={'Promise ' + stamp(d.followup.due)} icon={ShieldCheck} />
            <Metric label="TIME TO CUTOFF" value={detail.minutes_to_cutoff >= 0 ? detail.minutes_to_cutoff + ' min' : 'Passed'} hint={stamp(d.agreement.cutoff)} icon={Clock3} />
            <Metric label="ANNUAL INCREASE" value={inr(d.price.increase)} hint={(d.price.bps / 100).toFixed(2) + '% over current'} icon={BarChart3} />
            <Metric label="PRICE APPROVAL" value={d.approval.cleared ? 'Cleared' : 'Pending'} hint={d.approval.over_limit ? 'Policy limit exceeded' : 'Within policy limits'} icon={FileCheck2} /></div>
          <div className="two-col"><Card><div className="card-heading"><div><div className="section-kicker">Financial overview</div><h2>Cost comparison</h2></div><button className="text-link" onClick={() => showEvidence(d.price.quote)}>View quotation <ArrowRight size={15} /></button></div>
            <div className="bars">{[
              ['Original agreement', d.agreement.original, 'muted'], ['Current signed cost', d.agreement.current, 'blue'],
              ['Proposed annual', d.price.annual, 'teal']].map(([label, value, tone]) => <div className="bar-row" key={label as string}>
                <div><span>{label}</span><strong>{inr(value as number)}</strong></div><div className="bar-track"><span className={'bar-fill ' + tone} style={{ width: `${Math.max(4, 100 * (value as number) / Math.max(d.agreement.original, d.agreement.current, d.price.annual))}%` }} /></div></div>)}</div>
            <div className="card-foot">Year one {inr(d.price.year_one)} <span>•</span> Mandatory dispatch {inr(detail.dispatch_annual)} <span>•</span> One-time mobilisation {inr(detail.mobilisation_once)}<br />Excluded: {detail.excluded.join(', ')}<p>{detail.supplier_claim_percent != null ? `Supplier claimed ${detail.supplier_claim_percent.toFixed(1)}%; the verified increase is ${(d.price.bps / 100).toFixed(1)}%. ` : ''}The verified rate compares recurring annual costs, including mandatory dispatch, against the current signed cost. One-time charges are separate. <button className="text-link inline" onClick={() => showEvidence(d.price.letter)}>Inspect supplier claim</button></p></div></Card>
            <Card><div className="card-heading"><div><div className="section-kicker">APPROVAL & FOLLOW-UP</div><h2>Decision controls</h2></div></div>
              <KeyValue label={'Finance · ' + detail.finance_name} value={<Pill label={detail.finance_decision || 'No vote for this quote'} tone={detail.finance_decision === 'cleared' ? 'good' : 'warn'} />} />
              <KeyValue label={'VP · ' + detail.vp_name} value={<Pill label={detail.vp_decision || 'No vote for this quote'} tone={detail.vp_decision === 'exception' || detail.vp_decision === 'approved' ? 'good' : 'warn'} />} />
              <KeyValue label="Policy rate limit" value={(detail.max_bps / 100).toFixed(2) + '%'} />
              <KeyValue label="Year-one limit" value={inr(detail.year_one_limit)} />
              <KeyValue label="Supplier contact" value={<Pill label={d.approval.paused ? 'Paused' : 'Not paused'} tone={d.approval.paused ? 'bad' : 'good'} />} />
              <KeyValue label="Reminder proposal" value={title(d.next.reminder)} />
              <KeyValue label="Reminder owner" value={detail.reminder_owner_name || 'None recorded'} />
              <KeyValue label="Reminder time" value={stamp(d.next.ring)} />
              <KeyValue label="Reminder record" value={d.next.ledger ? <button className="text-link" onClick={() => showEvidence(d.next.ledger)}>Inspect record</button> : 'None'} /></Card></div>
          <Card className="booking-card"><div className="card-heading"><div><div className="section-kicker">BOOKING VERIFICATION</div><h2>Delivery evidence</h2></div><Pill label={title(d.followup.state)} tone={d.followup.receipt ? 'good' : 'warn'} /></div>
            <div className="booking-grid"><KeyValue label="Current owner" value={detail.owner_name} /><KeyValue label="Accepted handoff" value={d.followup.handoff ? <button className="text-link" onClick={() => showEvidence(d.followup.handoff)}>Inspect handoff</button> : 'None'} /><KeyValue label="Original promise" value={stamp(d.followup.due)} /><KeyValue label="Agreement desk" value={d.agreement.desk} /><KeyValue label="Valid delivery receipt" value={d.followup.receipt ? <button className="text-link" onClick={() => showEvidence(d.followup.receipt)}>Inspect delivery</button> : 'None found'} /><KeyValue label="Rejected shortcut" value="Chat and drafts do not prove delivery" /></div></Card>
          {detail.supplier_draft && <Card className="draft-card"><div><div className="section-kicker">CAPACITY ONLY · UNSENT DRAFT</div><h2>Supplier message for review</h2><p>To {d.agreement.desk}</p></div>
            <blockquote>{detail.supplier_draft}</blockquote><button className="button secondary" onClick={copyDraft}>{copied ? <Check size={16} /> : <ClipboardCopy size={16} />}{copied ? 'Copied' : 'Copy draft'}</button></Card>}
        </>}

        {authorized && d && nav === 'AI Assistant' && <div className="assistant-grid"><Card className="chat-card"><div className="card-heading"><div><div className="section-kicker">Verified assistant · {stamp(current.question.at)}</div><h2>Ask CHIEF</h2></div><Pill label="Verified facts" tone="good" /></div>
          <div className="chat-scroll"><div className="assistant-intro"><div className="assistant-avatar"><BrainCircuit size={19} /></div><div><strong>How can I help with this decision?</strong><p>Ask about booking, price, approvals, ownership, or evidence. Answers use the selected authorized snapshot.</p></div></div>
            {messages.map((m, i) => <div className={'message ' + m.role} key={i}><span>{m.text}</span>{m.role === 'assistant' && <button className="message-copy" onClick={() => copyAnswer(m.text)}><Copy size={13} />{copied ? 'Copied' : 'Copy answer'}</button>}{m.refs?.length ? <small>Supporting evidence: {m.refs.map(id => <button key={id} onClick={() => showEvidence(id)}>Inspect record</button>)}</small> : null}</div>)}</div>
          <div className="suggestions">{['Are the 12 buses reserved?', 'Why is the actual price increase higher?', 'Has Finance approved the quotation?', 'Who is responsible for the reservation?', 'What should we do before the cutoff?', 'Why was the earlier email rejected?'].map(q => <button key={q} disabled={busy} onClick={() => ask(q)}>{q}</button>)}</div>
          <form className="chat-form" onSubmit={e => { e.preventDefault(); ask() }}><input value={chatInput} onChange={e => setChatInput(e.target.value)} placeholder="Ask about this task..." maxLength={240} /><button type="submit" disabled={busy || !chatInput.trim()} aria-label="Send question"><Send size={18} /></button></form></Card>
          <div className="assistant-side"><Card><div className="section-kicker">ENGINE VERDICT</div><h2>{title(d.next.action)}</h2><p>{d.followup.receipt ? 'A qualifying booking receipt is present.' : 'No qualifying booking receipt is present.'} Price is {d.approval.cleared ? 'cleared' : 'not fully cleared'}.</p>
            <div className="source-list"><span>Signed agreement</span><button onClick={() => showEvidence(d.agreement.source)}>Inspect source</button><span>Current quotation</span><button onClick={() => showEvidence(d.price.quote)}>Inspect quotation</button></div></Card>
            <Card><div className="gemini-head"><Sparkles size={20} /><div><h2>AI explanation</h2><p>Optional prose from sanitized, synthetic categories.</p></div></div>
              <div className="ai-status"><Pill label={aiStatus?.enabled ? 'Gemini configured' : 'Local fallback ready'} tone={aiStatus?.enabled ? 'good' : 'neutral'} /> <span>{aiStatus?.model || '—'}</span></div>
              <button className="button primary full" disabled={busy} onClick={explain}><Sparkles size={16} /> Explain with Gemini</button>
              {prose && <div className="prose-result"><strong>{prose.source === 'gemini' ? 'Live Gemini response' : prose.source === 'gemini_cached' ? 'Cached Gemini response' : 'Local deterministic explanation'}</strong><p>{prose.explanation}</p>{(prose as any).error && <p className="ai-error">Gemini unavailable: {(prose as any).error}</p>}<small>Verified facts and evidence remain in the engine verdict.</small></div>}</Card></div></div>}

        {authorized && d && nav === 'Evidence' && <><div className="section-intro"><div><h2>Supporting records</h2><p>Only records authorized for this room and review time are shown.</p></div><Pill label={`${current.evidence?.length || 0} relevant records`} /></div>
          <div className="filter-row"><button className={evidenceFilter === 'all' ? 'selected' : ''} onClick={() => setEvidenceFilter('all')}>All records</button>{['agreement', 'quotation', 'supplier mail', 'finance sign-off', 'VP sign-off', 'delivery receipt', 'chat'].map(type => <button key={type} className={evidenceFilter === type ? 'selected' : ''} onClick={() => setEvidenceFilter(type)}>{title(type)}</button>)}</div>
          <div className="evidence-list">{current.evidence?.filter(item => evidenceFilter === 'all' || item.type === evidenceFilter).map(item => <button className="evidence-item" key={item.id} onClick={() => setSelectedEvidence(item)}><div className="evidence-icon">{item.status === 'accepted' ? <FileCheck2 size={18} /> : <CircleAlert size={18} />}</div>
            <div className="evidence-main"><div><strong>{title(item.type)}</strong></div><p>{item.reason}</p></div><div className="evidence-end"><Pill label={item.status} tone={item.status === 'accepted' ? 'good' : 'bad'} /><span>{stamp(item.at)}</span></div><ArrowRight size={15} /></button>)}</div>{!current.evidence?.some(item => evidenceFilter === 'all' || item.type === evidenceFilter) && <div className="empty-panel">No authorized {evidenceFilter === 'all' ? 'records' : evidenceFilter + ' records'} at this review time.</div>}
          {selectedEvidence && <div className="dialog-backdrop" onClick={() => setSelectedEvidence(null)}><section className="evidence-dialog" role="dialog" aria-modal="true" aria-label="Evidence details" onClick={e => e.stopPropagation()}><button className="dialog-close" onClick={() => setSelectedEvidence(null)} aria-label="Close evidence"><X size={18} /></button><div className="section-kicker">Record details</div><h2>{title(selectedEvidence.type)}</h2><KeyValue label="Verification" value={selectedEvidence.status} /><KeyValue label="Relevant time" value={stamp(selectedEvidence.at)} /><KeyValue label="Why it matters" value={selectedEvidence.reason} /><p className="record-excerpt">{selectedEvidence.excerpt || 'Structured record'}</p><KeyValue label="Audit record ID" value={selectedEvidence.id} /></section></div>}</>}

        {authorized && d && nav === 'Decision History' && <><Card className="timeline-card"><div className="card-heading"><div><div className="section-kicker">Decision history</div><h2>How the decision changed</h2><p>Each point is a real review time. The decision uses only records available then.</p></div>
          <button className="button secondary" onClick={() => setPlaying(!playing)}>{playing ? <Square size={15} /> : <Play size={15} />}{playing ? 'Stop' : 'Autoplay'}</button></div>
          <div className="timeline-track">{timeline.map((point, index) => <button className={'time-point ' + (point.id === question ? 'selected' : '')} key={point.id} onClick={() => selectPoint(point.id)}><span className="time-dot">{index + 1}</span><strong>{new Date(point.at).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: false, timeZone: 'Asia/Kolkata' })}</strong><small>{point.title}</small></button>)}</div></Card>
          <div className="two-col"><Card><div className="section-kicker">Decision at this time</div><h2>{stamp(current.question.at)}</h2><KeyValue label="Quotation" value={<button className="text-link" onClick={() => showEvidence(d.price.quote)}>Inspect quotation</button>} /><KeyValue label="Proposed annual" value={inr(d.price.annual)} /><KeyValue label="Price cleared" value={d.approval.cleared ? 'Yes' : 'No'} /><KeyValue label="Owner" value={detail.owner_name} /><KeyValue label="Booking receipt" value={d.followup.receipt ? <button className="text-link" onClick={() => showEvidence(d.followup.receipt)}>Inspect delivery</button> : 'None'} /><KeyValue label="Reminder" value={title(d.next.reminder)} /><KeyValue label="Next action" value={title(d.next.action)} /></Card>
          <Card><div className="section-kicker">What changed</div><h2>{changes.length ? `${changes.length} changes detected` : 'Select another point'}</h2>{changes.length ? changes.map(([name, before, after]) => <div className="change-row" key={name}><span>{name}</span><div><del>{before}</del><ArrowRight size={13} /><strong>{after}</strong></div></div>) : <p className="empty-copy">Choose another review time to compare the verified decisions.</p>}</Card></div></>}

        {nav === 'Scenario Analysis' && <><Card className="simulation-note"><Activity size={21} /><div><strong>Simulation workspace</strong><p>Explore possible changes. No action sends a message, books capacity, or approves spending.</p></div><button className="button secondary" onClick={resetSimulation}><RotateCcw size={15} /> Reset scenarios</button></Card>
          <div className="simulation-grid">{simulations.map(([id, label]) => <button className="sim-button" key={id} disabled={busy || !authorized} onClick={() => runSimulation(id)}><span>{label}</span><ArrowRight size={16} /></button>)}</div>
          {simulation && <div className="two-col"><Card><div className="section-kicker">Scenario applied</div><h2>{simulations.find(([id]) => id === simulation.event)?.[1]}</h2><KeyValue label="Applied" value={simulation.applied ? 'Yes' : 'No · duplicate ignored'} /><KeyValue label="Decision before" value={simulation.before?.decision?.next ? title(simulation.before.decision.next.action) : 'Hidden after revocation'} /><KeyValue label="Update + answer" value={simulation.update_ms + ' ms'} /></Card><Card><div className="section-kicker">Decision after</div><h2>{simulation.after?.authorized ? title(simulation.after.decision.next.action) : 'Access revoked'}</h2>
            {simulation.after?.authorized ? <><KeyValue label="Quotation" value={simulation.before?.decision?.price?.quote !== simulation.after.decision.price.quote ? 'Updated eligible revision' : 'Current eligible revision'} /><KeyValue label="Owner" value={simulation.after.detail.owner_name} /><KeyValue label="Receipt" value={simulation.after.decision.followup.receipt ? 'Verified delivery' : 'None'} /><KeyValue label="Reminder" value={title(simulation.after.decision.next.reminder)} /></> : <p>All five decision groups are now null. Previous private details were omitted from the revocation response.</p>}</Card></div>}</>}

        {nav === 'System Performance' && metrics && <><div className="metrics-grid"><Metric label="OFFICIAL CHECKER" value={`${metrics.checker.pilot_points + metrics.checker.rollout_points} / 40`} hint="Pilot 20 · Rollout 20" icon={CheckCircle2} /><Metric label="CORRECT GROUPS" value={`${metrics.checker.correct_groups} / ${metrics.checker.total_groups}`} hint="Both datasets" icon={FileCheck2} /><Metric label="AUTOMATED TESTS" value={`${metrics.tests.passed} passed`} hint={`${metrics.tests.failed} failed`} icon={ShieldCheck} /><Metric label="EXTERNAL API CALLS" value={String(aiStatus?.calls || 0)} hint="Official checker: zero" icon={BrainCircuit} /></div>
          <div className="two-col"><Card><div className="section-kicker">FULL EXECUTION · SECONDS</div><h2>Scan vs indexed</h2>{[1000, 10000].map(size => { const scan = metrics.runs.find((r: any) => r.size === size && r.approach === 'scan'); const indexed = metrics.runs.find((r: any) => r.size === size && r.approach === 'indexed'); return <div className="perf-group" key={size}><strong>{size.toLocaleString()} employees <span>{(scan.seconds / indexed.seconds).toFixed(2)}× faster</span></strong><div><small>Scan</small><div className="bar-track"><span className="bar-fill muted" style={{ width: '100%' }} /></div><em>{scan.seconds}s</em></div><div><small>Indexed</small><div className="bar-track"><span className="bar-fill teal" style={{ width: `${indexed.seconds / scan.seconds * 100}%` }} /></div><em>{indexed.seconds}s</em></div></div> })}</Card>
          <Card><div className="section-kicker">MEASUREMENT DETAILS</div><h2>Speed ↔ memory</h2><p>{metrics.method}</p><div className="perf-table"><div><strong>Size</strong><strong>Approach</strong><strong>Peak MiB</strong><strong>Update ms</strong></div>{metrics.runs.map((r: any) => <div key={r.size + r.approach}><span>{r.size.toLocaleString()}</span><span>{r.approach}</span><span>{r.python_peak_mib}</span><span>{r.update_ms}</span></div>)}</div><p className="small-note">The index uses more Python memory in exchange for faster lookups. Machine: {metrics.machine}.</p></Card></div>
          <Card><div className="section-kicker">AI USAGE · SEPARATE FROM OFFICIAL EVALUATION</div><div className="ai-cost"><span>Calls attempted: <strong>{aiStatus?.calls || 0} / {aiStatus?.max_calls || 20}</strong></span><span>Tokens: <strong>{(aiStatus?.input_tokens || 0) + (aiStatus?.output_tokens || 0)}</strong></span><span>Paid tier estimate: <strong>${aiStatus?.paid_tier_estimate_usd || 0}</strong></span></div><p className="small-note">Actual billed cost is unknown until checked with the provider. The benchmark capture had zero external calls and zero cost.</p></Card></>}

        {nav === 'Security & Access' && <><Card className="security-hero"><div className="security-mark"><LockKeyhole size={24} /></div><div><div className="section-kicker">Backend enforced</div><h2>Evidence stays within its organization, room, viewer, and time.</h2><p>Each sample review has a fixed simulated viewer and timestamp. Changing reviews may switch the simulated viewer. Unauthorized decisions return five null groups. Production login is outside this demo.</p></div></Card>
          <div className="two-col"><Card><div className="section-kicker">LOCAL SECURITY FIXTURE</div><h2>Run live checks</h2><p>Tests use synthetic viewers and an in-memory prompt injection record. No official files change.</p><button className="button primary" onClick={runSecurity} disabled={busy || !question}><ShieldCheck size={16} /> Run security checks</button>
            {security && <div className="security-results">{Object.entries(security).filter(([key]) => key !== 'note').map(([key, value]) => <div key={key}><span>{title(key)}</span><Pill label={value ? 'Pass' : 'Fail'} tone={value ? 'good' : 'bad'} /></div>)}</div>}</Card>
            <Card><div className="section-kicker">PRIVACY CONTROLS</div><h2>Designed for safe demos</h2><div className="security-points"><p><CheckCircle2 size={17} /> Access checked before evidence retrieval.</p><p><CheckCircle2 size={17} /> Future and withdrawn material excluded from historical answers.</p><p><CheckCircle2 size={17} /> Gemini receives synthetic categories only.</p><p><CheckCircle2 size={17} /> No mail, spending, booking, or reminder service is connected.</p></div></Card></div></>}
        {nav === 'Settings' && <div className="two-col"><Card><div className="section-kicker">Appearance</div><h2>Theme preference</h2><div className="setting-choice"><button className={theme === 'light' ? 'selected' : ''} onClick={() => setTheme('light')}>Light</button><button className={theme === 'dark' ? 'selected' : ''} onClick={() => setTheme('dark')}>Dark</button></div><p>Your preference is stored in this browser.</p><div className="section-kicker">Workspace</div><KeyValue label="Sample environment" value={datasets.find(x => x.id === dataset)?.label} /><KeyValue label="Contract" value="Pune Employee Transport — Fleet Renewal" /><KeyValue label="Simulated viewer" value={detail?.viewer_name || 'Unavailable'} /></Card><Card><div className="section-kicker">AI integration</div><h2>Gemini configuration</h2><KeyValue label="Availability" value={aiStatus?.enabled ? 'Configured' : 'Local explanation only'} /><KeyValue label="Model" value={aiStatus?.model || 'Unavailable'} /><KeyValue label="Calls attempted this server session" value={`${aiStatus?.calls || 0} / ${aiStatus?.max_calls || 0}`} /><KeyValue label="Input tokens" value={aiStatus?.input_tokens || 0} /><KeyValue label="Output tokens" value={aiStatus?.output_tokens || 0} /><KeyValue label="Last response latency" value={aiStatus?.last_latency_ms ? `${aiStatus.last_latency_ms} ms` : 'No live response this session'} /><KeyValue label="Last error" value={aiStatus?.last_error || 'None'} /><p>Only abstract, synthetic categories are sent. The API key stays on the server.</p></Card></div>}
        <footer>CHIEF <span>•</span> Clarity in every decision <span>•</span> Read-only sample workspace <span>•</span> Scenario actions are simulations</footer>
      </div>
    </main>
  </div>
}
