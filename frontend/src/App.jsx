import { useEffect, useState, useCallback } from 'react'
import { Activity, ClipboardCheck, Factory, Gauge, LayoutDashboard, Menu, Moon, Sun, Trash2, Wrench, Zap, ShieldCheck, ArrowRight, Search } from 'lucide-react'

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
const PLANT = import.meta.env.VITE_PLANT_NAME || 'North Plant'
const SITE = import.meta.env.VITE_SITE_LABEL || 'Production floor 01'
const TECH = import.meta.env.VITE_TECHNICIAN_NAME || 'Jordan Davis'
const INIT = TECH.split(/\s+/).map(n => n[0]).slice(0, 2).join('').toUpperCase()
const fmt = n => Number(n).toLocaleString()
const STATUSES = ['Open', 'In progress', 'Completed']
const SLIDERS = [
  ['air_temp', 'Air temperature', 'K', 295, 305, 0.1], ['process_temp', 'Process temperature', 'K', 305, 314, 0.1],
  ['rotational_speed', 'Rotational speed', 'rpm', 1100, 2900, 10], ['torque', 'Torque', 'Nm', 3, 77, 0.5], ['tool_wear', 'Tool wear', 'min', 0, 253, 1]]
const FORM0 = { type: 'M', air_temp: 300, process_temp: 310, rotational_speed: 1500, torque: 40, tool_wear: 100 }

async function call(path, opts) {
  try {
    const r = await fetch(API + path, { headers: { 'Content-Type': 'application/json' }, ...opts })
    if (r.status === 204) return null
    const body = await r.json()
    if (!r.ok) throw new Error(typeof body.detail === 'string' ? body.detail : 'Request failed')
    return body
  } catch (e) { throw new Error(e.message === 'Failed to fetch' ? 'API unreachable. Start the backend and retry.' : e.message) }
}

export default function App() {
  const [page, setPage] = useState('overview'), [dark, setDark] = useState(() => localStorage.getItem('theme') === 'dark')
  const [open, setOpen] = useState(false), [data, setData] = useState(null), [online, setOnline] = useState(false)
  const [orders, setOrders] = useState([]), [toast, setToast] = useState(''), [error, setError] = useState('')
  const [form, setForm] = useState(FORM0), [machine, setMachine] = useState('M-01'), [result, setResult] = useState(null), [busy, setBusy] = useState(false)
  const notify = m => { setToast(m); setTimeout(() => setToast(''), 2600) }

  useEffect(() => { document.documentElement.dataset.theme = dark ? 'dark' : 'light'; localStorage.setItem('theme', dark ? 'dark' : 'light') }, [dark])
  const load = useCallback(async () => {
    try { setData(await call('/dashboard')); setOrders(await call('/work-orders')); setOnline(true); setError('') }
    catch (e) { setOnline(false); setError(e.message) }
  }, [])
  useEffect(() => { load() }, [load])

  const go = p => { setPage(p); setOpen(false); window.scrollTo({ top: 0, behavior: 'smooth' }) }
  async function predict(e) {
    e.preventDefault(); setBusy(true); setError('')
    try { setResult(await call('/predict', { method: 'POST', body: JSON.stringify({ ...form, air_temp: +form.air_temp, process_temp: +form.process_temp, rotational_speed: +form.rotational_speed, torque: +form.torque, tool_wear: +form.tool_wear }) })) }
    catch (e) { setError(e.message) } finally { setBusy(false) }
  }
  async function createOrder() {
    try {
      const o = await call('/work-orders', { method: 'POST', body: JSON.stringify({ machine_id: machine.trim(), risk_level: result.risk_level, failure_probability: result.failure_probability, recommended_action: result.recommended_action, assigned_to: TECH }) })
      setOrders(x => [o, ...x]); notify(`Work order created for ${o.machine_id}`); go('orders')
    } catch (e) { setError(e.message) }
  }
  async function patch(id, changes) {
    try { const u = await call(`/work-orders/${id}`, { method: 'PATCH', body: JSON.stringify(changes) }); setOrders(x => x.map(o => o.id === id ? u : o)) }
    catch (e) { setError(e.message) }
  }
  async function remove(id) {
    try { await call(`/work-orders/${id}`, { method: 'DELETE' }); setOrders(x => x.filter(o => o.id !== id)); notify('Work order deleted') }
    catch (e) { setError(e.message) }
  }
  const active = orders.filter(o => o.status !== 'Completed').length
  const titles = { overview: ['Maintenance overview', 'Fleet failure patterns and model insights at a glance.'], assess: ['Machine health', 'Enter live sensor readings to get an AI risk assessment.'], orders: ['Work orders', 'Track technician work from Open to Completed.'] }

  return <div className="shell">
    <aside className={`side ${open ? 'open' : ''}`}>
      <div className="brand"><span className="logo"><Activity size={19} /></span><span>FORGE<small>PLANT INTELLIGENCE</small></span></div>
      {[['overview', 'Overview', LayoutDashboard], ['assess', 'Machine health', Gauge], ['orders', 'Work orders', ClipboardCheck]].map(([k, l, I]) =>
        <button key={k} className={`nav ${page === k ? 'on' : ''}`} onClick={() => go(k)}><I size={18} /> {l}{k === 'orders' && active > 0 && <span className="count">{active}</span>}</button>)}
      <div className="plant"><span className="av">{INIT}</span><span><b>{PLANT}</b><small>{SITE} · {TECH}</small></span></div>
    </aside>
    <main className="main">
      <header className="top">
        <button className="icon-btn menu" onClick={() => setOpen(!open)} aria-label="Menu"><Menu size={18} /></button>
        <span className="status"><i className={`dot ${online ? 'ok' : ''}`} /> {online ? 'Analysis service connected' : 'Disconnected'}</span>
        <button className="icon-btn" onClick={() => setDark(!dark)} aria-label="Toggle theme">{dark ? <Sun size={17} /> : <Moon size={17} />}</button>
      </header>
      <div className="content">
        <div className="head"><h1>{titles[page][0]}</h1><p>{titles[page][1]}</p></div>
        {error && <div className="err">{error}</div>}
        {page === 'overview' && <Overview data={data} go={go} />}
        {page === 'assess' && <Assess {...{ form, setForm, machine, setMachine, result, busy, predict, createOrder }} />}
        {page === 'orders' && <Orders {...{ orders, patch, remove, go }} />}
      </div>
    </main>
    {toast && <div className="toast">{toast}</div>}
  </div>
}

const Kpi = ({ icon: I, label, value, foot, g }) => <div className="card kpi"><div className={`ic ${g}`}><I size={20} /></div><small>{label}</small><b>{value}</b><span>{foot}</span></div>
const Bars = ({ rows, suffix = '', scale = 1 }) => rows.map(r => <div className="bar" key={r.label}><span>{r.label}</span><div className="track"><div className="fill" style={{ width: `${Math.max(r.value * scale, 2)}%` }} /></div><b>{r.shown ?? r.value}{suffix}</b></div>)

function Overview({ data, go }) {
  if (!data) return <div className="grid4">{[0, 1, 2, 3].map(i => <div key={i} className="card"><div className="skeleton" /></div>)}</div>
  const maxMode = Math.max(...data.failure_modes.map(m => m.count), 1), maxImp = Math.max(...data.feature_importance.map(f => f.importance), 0.01)
  return <>
    <div className="grid4">
      <Kpi icon={Factory} g="g-a" label="Historical records" value={fmt(data.total_machines)} foot="Machines in dataset" />
      <Kpi icon={ShieldCheck} g="g-b" label="Healthy runs" value={`${(100 - data.failure_rate).toFixed(1)}%`} foot="No failure recorded" />
      <Kpi icon={Zap} g="g-c" label="Failure events" value={fmt(data.failures)} foot={`${data.failure_rate}% of records`} />
      <Kpi icon={Gauge} g="g-d" label="Model ROC AUC" value={`${(data.model.test_roc_auc * 100).toFixed(1)}%`} foot={data.model.final_model} />
    </div>
    <div className="card hero"><div><h2>Check live readings before scheduling maintenance</h2><p>Get a failure probability, risk level and a recommended response in seconds.</p></div>
      <button className="btn light" onClick={() => go('assess')}>Assess a machine <ArrowRight size={16} /></button></div>
    <div className="grid2">
      <div className="card"><h2>Failure rate by product type</h2><p className="sub">Share of machines that failed</p>
        <Bars scale={5} suffix="%" rows={data.by_type.map(t => ({ label: `Type ${t.type}`, value: t.rate }))} /></div>
      <div className="card"><h2>Failure modes</h2><p className="sub">Event counts by root cause</p>
        <Bars scale={100 / maxMode} rows={data.failure_modes.map(m => ({ label: m.name, value: m.count }))} /></div>
    </div>
    <div className="grid2">
      <div className="card"><h2>What drives the model</h2><p className="sub">Feature importance from the Random Forest</p>
        <Bars scale={100 / maxImp} rows={data.feature_importance.slice(0, 6).map(f => ({ label: f.feature.replace(/_/g, ' '), value: f.importance, shown: (f.importance * 100).toFixed(1) + '%' }))} /></div>
      <div className="card"><h2>Model performance</h2><p className="sub">Validated on held-out test data</p>
        <Bars scale={100} rows={[['Precision', data.model.test_precision], ['Recall', data.model.test_recall], ['F1 score', data.model.test_f1], ['ROC AUC', data.model.test_roc_auc]].map(([l, v]) => ({ label: l, value: v, shown: (v * 100).toFixed(1) + '%' }))} /></div>
    </div>
  </>
}

function Gauge_({ p, risk }) {
  const c = { High: '#ef4444', Medium: '#f59e0b', Low: '#10b981' }[risk] || '#6366f1', len = 251, off = len * (1 - p)
  return <div className="gauge"><svg viewBox="0 0 200 120" width="200"><path d="M20 100A80 80 0 0 1 180 100" fill="none" stroke="var(--surface2)" strokeWidth="16" strokeLinecap="round" />
    <path d="M20 100A80 80 0 0 1 180 100" fill="none" stroke={c} strokeWidth="16" strokeLinecap="round" strokeDasharray={len} strokeDashoffset={off} style={{ transition: 'stroke-dashoffset .9s' }} /></svg>
    <b>{Math.round(p * 100)}%</b><small>failure probability</small></div>
}

function Assess({ form, setForm, machine, setMachine, result, busy, predict, createOrder }) {
  const set = (k, v) => setForm(f => ({ ...f, [k]: v }))
  return <div className="grid2">
    <form className="card" onSubmit={predict}><h2>Sensor readings</h2><p className="sub">Adjust the sliders or type exact values</p>
      <div className="form">
        <label className="field">Asset ID<input type="text" value={machine} maxLength="80" required onChange={e => setMachine(e.target.value)} /></label>
        <label className="field">Product type<select value={form.type} onChange={e => set('type', e.target.value)}><option value="L">L · Low quality</option><option value="M">M · Medium quality</option><option value="H">H · High quality</option></select></label>
        {SLIDERS.map(([k, l, u, min, max, step]) => <label className="field" key={k}><span className="row">{l}<em>{form[k]} {u}</em></span>
          <input type="range" min={min} max={max} step={step} value={Math.min(Math.max(form[k], min), max)} onChange={e => set(k, e.target.value)} />
          <input type="number" step="any" value={form[k]} onChange={e => set(k, e.target.value)} required /></label>)}
      </div>
      <div style={{ marginTop: 20 }}><button className="btn" disabled={busy}><Search size={16} /> {busy ? 'Analyzing…' : 'Analyze machine'}</button></div>
    </form>
    <div className="card result"><h2 style={{ justifySelf: 'start' }}>Risk assessment</h2>
      <Gauge_ p={result?.failure_probability ?? 0} risk={result?.risk_level} />
      {result ? <><span className={`pill ${result.risk_level}`}>{result.risk_level} risk</span><p>{result.recommended_action}</p>
        <button type="button" className="btn" onClick={createOrder}><Wrench size={16} /> Create work order for {machine}</button></>
        : <p>Run an analysis to see the failure probability and recommended action.</p>}
    </div>
  </div>
}

function Orders({ orders, patch, remove, go }) {
  if (!orders.length) return <div className="empty">No work orders yet. <br /><br /><button className="btn" onClick={() => go('assess')}>Assess a machine <ArrowRight size={16} /></button></div>
  return <div className="board">{STATUSES.map(s => { const list = orders.filter(o => o.status === s)
    return <div className="col" key={s}><h3><span>{s}</span><span>{list.length}</span></h3>
      {list.length === 0 && <div className="empty">Nothing here</div>}
      {list.map(o => <div className="card order" key={o.id}>
        <div className="meta"><span className={`pill ${o.risk_level}`}>{o.risk_level}</span><span>{Math.round(o.failure_probability * 100)}% · #{o.id}</span></div>
        <b>{o.machine_id}</b><p>{o.recommended_action}</p>
        <div className="acts"><input type="text" placeholder="Unassigned" defaultValue={o.assigned_to || ''} onBlur={e => e.target.value !== (o.assigned_to || '') && patch(o.id, { assigned_to: e.target.value || null })} />
          <input type="date" defaultValue={o.due_date || ''} onBlur={e => e.target.value !== (o.due_date || '') && patch(o.id, { due_date: e.target.value || null })} /></div>
        <div className="acts" style={{ gridTemplateColumns: '1fr auto' }}><select value={o.status} onChange={e => patch(o.id, { status: e.target.value })}>{STATUSES.map(x => <option key={x}>{x}</option>)}</select>
          <button className="icon-btn" style={{ width: 34, height: 34 }} onClick={() => remove(o.id)} aria-label="Delete"><Trash2 size={15} /></button></div>
        <div className="meta">Created {new Date(o.created_at).toLocaleDateString()}</div></div>)}</div> })}</div>
}
