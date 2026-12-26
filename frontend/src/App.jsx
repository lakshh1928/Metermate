import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowLeft, ArrowRight, Building2, Check, ChevronRight, Download, FileText,
  LayoutDashboard, LogOut, Moon, Pencil, Plus, Search, Settings, Sun, Users, Wallet, X, Zap,
} from "lucide-react";
import { api, getAuthToken, onUnauthorized, setAuthToken } from "./api.js";
import { calculateBill, isValidBackup } from "./billing.js";
import { exportBill } from "./export.js";

const STORAGE_KEY = "metermate-data-v1";
const MIGRATED_KEY = "metermate-browser-migrated-at";
const defaultData = { user: null, properties: [], tenants: [], bills: [], rate: 13 };
const localISODate = () => {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
};
const money = (value) => new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 2 }).format(Number(value) || 0);
const number = (value) => new Intl.NumberFormat("en-IN", { maximumFractionDigits: 2 }).format(Number(value) || 0);
const formatDate = (value) => {
  if (!value) return "—";
  const date = new Date(`${value}T00:00:00`);
  return Number.isNaN(date.getTime()) ? "—" : date.toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
};
const initials = (value = "") => value.trim().split(/\s+/).slice(0, 2).map((part) => part[0] || "").join("").toUpperCase() || "T";
const fieldValue = (form, name) => String(new FormData(form).get(name) || "").trim();
const safeTheme = () => {
  try { return localStorage.getItem("metermate-theme") === "dark" ? "dark" : "light"; }
  catch { return "light"; }
};

function IconButton({ children, label, ...props }) {
  return <button className="icon-button" type="button" aria-label={label} title={label} {...props}>{children}</button>;
}
function Button({ children, variant = "secondary", size, ...props }) {
  return <button className={`button button-${variant}${size ? ` button-${size}` : ""}`} {...props}>{children}</button>;
}
function PageHeading({ eyebrow, title, description, action }) {
  return <div className="page-heading"><div><p className="eyebrow">{eyebrow}</p><h1>{title}</h1><p>{description}</p></div>{action ? <div className="heading-actions">{action}</div> : null}</div>;
}
function EmptyState({ title, text, action, icon: Symbol = Building2 }) {
  return <div className="empty-state"><span className="empty-state-symbol"><Symbol size={20} /></span><h3>{title}</h3><p>{text}</p>{action}</div>;
}
function StatusBadge({ status }) {
  const className = status === "Paid"
    ? "paid"
    : status === "Partially paid"
      ? "partial"
      : status === "Carried forward"
        ? "carried"
        : "outstanding";
  return <span className={`badge ${className}`}>{status}</span>;
}

function Modal({ title, description, onClose, children, wide = false }) {
  useEffect(() => {
    const handleKey = (event) => { if (event.key === "Escape") onClose(); };
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [onClose]);
  return <div className="modal-scrim" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose(); }}>
    <section className={`modal-card${wide ? " modal-wide" : ""}`} role="dialog" aria-modal="true" aria-labelledby="modal-title">
      <header className="modal-head"><div><h2 id="modal-title">{title}</h2><p>{description}</p></div><IconButton label="Close dialog" onClick={onClose}><X size={17} /></IconButton></header>
      <div className="modal-body">{children}</div>
    </section>
  </div>;
}

function AuthScreen({ onAuthenticated, theme, onToggleTheme }) {
  const [mode, setMode] = useState("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const endpoint = mode === "login" ? "/auth/login" : "/auth/register";
      const body = mode === "login" ? { email, password } : { name, email, password };
      const result = await api(endpoint, { method: "POST", body });
      setAuthToken(result.token);
      await onAuthenticated();
    } catch (exception) {
      setError(exception.message || "Authentication failed.");
    } finally {
      setSubmitting(false);
    }
  };

  return <main className="auth-screen">
    <div className="auth-topbar">
      <div className="auth-brand"><span className="brand-mark"><Zap size={22} fill="currentColor" /></span><span className="brand-copy"><strong>meter<span>mate</span></strong><small>PROPERTY UTILITIES</small></span></div>
      <button className="theme-toggle" type="button" onClick={onToggleTheme}>{theme === "light" ? <Moon size={16} /> : <Sun size={16} />}<span>{theme === "light" ? "Night" : "Day"}</span></button>
    </div>
    <section className="auth-card">
      <p className="eyebrow">PRIVATE WORKSPACE</p>
      <h1>{mode === "login" ? "Sign in to MeterMate" : "Create your account"}</h1>
      <p className="auth-sub">{mode === "login" ? "Manage your own properties, tenants, and electricity bills." : "Each account gets its own private properties, tenants, and bill history."}</p>
      <div className="auth-tabs" role="tablist">
        <button type="button" role="tab" aria-selected={mode === "login"} className={`auth-tab${mode === "login" ? " is-active" : ""}`} onClick={() => { setMode("login"); setError(""); }}>Sign in</button>
        <button type="button" role="tab" aria-selected={mode === "register"} className={`auth-tab${mode === "register" ? " is-active" : ""}`} onClick={() => { setMode("register"); setError(""); }}>Create account</button>
      </div>
      <form onSubmit={submit}>
        {mode === "register" ? <div className="field"><label htmlFor="auth-name">Full name</label><input id="auth-name" type="text" maxLength="70" placeholder="Your name" value={name} onChange={(event) => setName(event.target.value)} required autoFocus /></div> : null}
        <div className="field"><label htmlFor="auth-email">Email address</label><input id="auth-email" type="email" maxLength="120" placeholder="you@example.com" value={email} onChange={(event) => setEmail(event.target.value)} required autoFocus={mode === "login"} /></div>
        <div className="field"><label htmlFor="auth-password">Password</label><input id="auth-password" type="password" minLength={mode === "register" ? 6 : 1} maxLength="128" placeholder={mode === "register" ? "At least 6 characters" : "Enter password"} value={password} onChange={(event) => setPassword(event.target.value)} required /></div>
        {error ? <p className="form-error" role="alert">{error}</p> : null}
        <div className="auth-submit"><Button type="submit" variant="primary" disabled={submitting}>{submitting ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}</Button></div>
      </form>
    </section>
  </main>;
}

function PropertyForm({ property, onSave, onDelete, onCancel, busy }) {
  const editing = Boolean(property);
  const submit = (event) => {
    event.preventDefault();
    onSave({ name: fieldValue(event.currentTarget, "name"), address: fieldValue(event.currentTarget, "address"), meterLabel: fieldValue(event.currentTarget, "meterLabel") });
  };
  return <form onSubmit={submit}>
    <div className="field"><label htmlFor="property-name">Property name</label><input id="property-name" name="name" maxLength="70" placeholder="e.g. Maple Residency" defaultValue={property?.name || ""} required autoFocus /></div>
    <div className="field"><label htmlFor="property-address">Address <span className="optional">(optional)</span></label><input id="property-address" name="address" maxLength="130" placeholder="Area, city or short address" defaultValue={property?.address || ""} /></div>
    <div className="field"><label htmlFor="meter-label">Meter label <span className="optional">(optional)</span></label><input id="meter-label" name="meterLabel" maxLength="45" placeholder="e.g. Ground floor meter" defaultValue={property?.meterLabel || ""} /></div>
    <div className="form-actions split-actions">{editing ? <Button type="button" variant="danger" disabled={busy} onClick={onDelete}>Delete property</Button> : <span />}
      <span><Button type="button" onClick={onCancel}>Cancel</Button><Button type="submit" variant="primary" disabled={busy}>{busy ? "Saving…" : editing ? "Save changes" : "Save property"}</Button></span>
    </div>
  </form>;
}

function TenantForm({ tenant, properties, propertyId, onSave, onDelete, onCancel, busy }) {
  const editing = Boolean(tenant);
  const submit = (event) => {
    event.preventDefault();
    onSave({ name: fieldValue(event.currentTarget, "name"), propertyId: fieldValue(event.currentTarget, "propertyId"), unit: fieldValue(event.currentTarget, "unit"), phone: fieldValue(event.currentTarget, "phone"), startReading: Number(new FormData(event.currentTarget).get("startReading")) });
  };
  return <form onSubmit={submit}>
    <div className="field"><label htmlFor="tenant-name">Tenant name</label><input id="tenant-name" name="name" maxLength="70" placeholder="Full name" defaultValue={tenant?.name || ""} required autoFocus /></div>
    <div className="field"><label htmlFor="tenant-property">Property</label><select id="tenant-property" name="propertyId" defaultValue={tenant?.propertyId || propertyId || properties[0]?.id || ""} required>{properties.map((property) => <option key={property.id} value={property.id}>{property.name}</option>)}</select></div>
    <div className="field-grid"><div className="field"><label htmlFor="tenant-unit">Room / unit <span className="optional">(optional)</span></label><input id="tenant-unit" name="unit" maxLength="40" placeholder="e.g. Flat 2B" defaultValue={tenant?.unit || ""} /></div><div className="field"><label htmlFor="tenant-phone">Phone <span className="optional">(optional)</span></label><input id="tenant-phone" name="phone" maxLength="30" placeholder="Phone number" defaultValue={tenant?.phone || ""} /></div></div>
    <div className="field"><label htmlFor="tenant-reading">Last known meter reading</label><input id="tenant-reading" name="startReading" type="number" min="0" step="0.01" defaultValue={tenant?.lastReading ?? tenant?.startReading ?? 0} required /><span className="field-help">The latest bill updates this reading automatically.</span></div>
    <div className="form-actions split-actions">{editing ? <Button type="button" variant="danger" disabled={busy} onClick={onDelete}>Delete tenant</Button> : <span />}
      <span><Button type="button" onClick={onCancel}>Cancel</Button><Button type="submit" variant="primary" disabled={busy}>{busy ? "Saving…" : editing ? "Save changes" : "Save tenant"}</Button></span>
    </div>
  </form>;
}

function BillForm({ tenants, rate, preferredTenantId, bill, onSave, onDelete, onCancel, busy }) {
  const editing = Boolean(bill);
  const [tenantId, setTenantId] = useState(bill?.tenantId || preferredTenantId || tenants[0]?.id || "");
  const selectedTenant = tenants.find((tenant) => tenant.id === tenantId) || tenants[0];
  const effectiveRate = editing ? Number(bill.rate) : Number(rate);
  const [previous, setPrevious] = useState(editing ? Number(bill.previous) : Number(selectedTenant?.lastReading ?? selectedTenant?.startReading ?? 0));
  const [present, setPresent] = useState(editing ? Number(bill.present) : Number(selectedTenant?.lastReading ?? selectedTenant?.startReading ?? 0));
  const [due, setDue] = useState(editing ? Number(bill.previousDue || 0) : Number(selectedTenant?.outstandingDue || 0));
  const [extraCharge, setExtraCharge] = useState(editing ? Number(bill.extraCharge || 0) : 0);
  const [extraChargeNote, setExtraChargeNote] = useState(editing ? (bill.extraChargeNote || "") : "");
  const [date, setDate] = useState(editing ? bill.date : localISODate());
  const [error, setError] = useState("");
  const calculation = useMemo(() => {
    try { return { value: calculateBill({ previous, current: present, rate: effectiveRate, due, extra: extraCharge }), error: "" }; }
    catch (exception) { return { value: null, error: exception.message }; }
  }, [previous, present, effectiveRate, due, extraCharge]);
  const chooseTenant = (value) => {
    setTenantId(value);
    const item = tenants.find((tenant) => tenant.id === value);
    const reading = Number(item?.lastReading ?? item?.startReading ?? 0);
    setPrevious(reading); setPresent(reading); setDue(Number(item?.outstandingDue || 0));
  };
  const submit = async (event) => {
    event.preventDefault();
    if (!calculation.value) { setError(calculation.error); return; }
    setError("");
    const payload = { date, previous: Number(previous), present: Number(present), due: Number(due || 0), extraCharge: Number(extraCharge || 0), extraChargeNote: extraChargeNote.trim() };
    await onSave(editing ? payload : { tenantId, ...payload });
  };
  return <form onSubmit={submit}>
    {editing
      ? <div className="field"><label htmlFor="bill-tenant-name">Tenant</label><input id="bill-tenant-name" type="text" value={`${bill.tenantName} · ${bill.propertyName}`} disabled /></div>
      : <div className="field"><label htmlFor="bill-tenant">Tenant</label><select id="bill-tenant" value={tenantId} onChange={(event) => chooseTenant(event.target.value)} required>{tenants.map((tenant) => <option key={tenant.id} value={tenant.id}>{tenant.name} · {tenant.propertyName || "Property"}</option>)}</select></div>}
    <div className="field-grid"><div className="field"><label htmlFor="bill-date">Bill date</label><input id="bill-date" type="date" value={date} onChange={(event) => setDate(event.target.value)} required /></div><div className="field"><label htmlFor="bill-rate">Price per unit</label><input id="bill-rate" type="text" value={`${money(effectiveRate)} / unit`} disabled /><span className="field-help">{editing ? "Uses the rate saved on this bill." : "Change the rate in Settings."}</span></div></div>
    <div className="field-grid"><div className="field"><label htmlFor="bill-previous">Previous meter reading</label><input id="bill-previous" type="number" min="0" step="0.01" value={previous} onChange={(event) => setPrevious(event.target.value)} required /></div><div className="field"><label htmlFor="bill-present">Present meter reading</label><input id="bill-present" type="number" min="0" step="0.01" value={present} onChange={(event) => setPresent(event.target.value)} required /></div></div>
    <div className="field-grid"><div className="field"><label htmlFor="bill-due">Previous due <span className="optional">(optional)</span></label><input id="bill-due" type="number" min="0" step="0.01" value={due} onChange={(event) => setDue(event.target.value)} /><span className="field-help">Prefilled from saved balance.</span></div><div className="field"><label htmlFor="bill-extra">Add-on / penalty <span className="optional">(optional)</span></label><input id="bill-extra" type="number" min="0" step="0.01" value={extraCharge} onChange={(event) => setExtraCharge(event.target.value)} /><span className="field-help">Late fee or extra charge.</span></div></div>
    <div className="field"><label htmlFor="bill-extra-note">Add-on reason <span className="optional">(optional)</span></label><input id="bill-extra-note" type="text" maxLength="120" placeholder="e.g. Late payment penalty, water motor fee" value={extraChargeNote} onChange={(event) => setExtraChargeNote(event.target.value)} /></div>
    <div className={`bill-live${calculation.error ? " invalid" : ""}`}><div><span>Estimated usage charge</span><small>{calculation.value ? `${number(calculation.value.units)} units × ${money(effectiveRate)} / unit` : calculation.error}</small></div><div className="bill-live-total"><strong>{money(calculation.value?.total ?? Number(due || 0) + Number(extraCharge || 0))}</strong><small>Total payable</small></div></div>
    {error ? <p className="form-error" role="alert">{error}</p> : null}
    <div className="form-actions split-actions">{editing ? <Button type="button" variant="danger" disabled={busy} onClick={onDelete}>Delete bill</Button> : <span />}
      <span><Button type="button" onClick={onCancel}>Cancel</Button><Button type="submit" variant="primary" disabled={busy || !calculation.value}>{busy ? "Saving…" : editing ? "Save & preview" : "Save & preview bill"}</Button></span>
    </div>
  </form>;
}

function SettleForm({ bill, onSave, onCancel, busy }) {
  const remaining = Math.max(0, Math.round((Number(bill.total || 0) - Number(bill.paidAmount || 0) + Number.EPSILON) * 100) / 100);
  const [mode, setMode] = useState("full");
  const [paidAmount, setPaidAmount] = useState(String(Math.round((remaining / 2 + Number.EPSILON) * 100) / 100));
  const [error, setError] = useState("");
  const parsedAmount = Number(paidAmount);
  const effectivePay = mode === "full" ? remaining : (Number.isFinite(parsedAmount) && parsedAmount > 0 ? Math.min(remaining, Math.round((parsedAmount + Number.EPSILON) * 100) / 100) : 0);
  const leftover = Math.max(0, Math.round((remaining - effectivePay + Number.EPSILON) * 100) / 100);

  const submit = async (event) => {
    event.preventDefault();
    if (mode === "partial" && (!Number.isFinite(parsedAmount) || parsedAmount <= 0)) {
      setError("Enter a payment amount greater than zero.");
      return;
    }
    setError("");
    await onSave({ mode, paidAmount: mode === "partial" ? parsedAmount : remaining });
  };

  return <form onSubmit={submit}>
    <div className="bill-math-box">
      <div className="bill-math-row"><span>Tenant</span><strong>{bill.tenantName}</strong></div>
      <div className="bill-math-row"><span>Total bill</span><strong>{money(bill.total)}</strong></div>
      {Number(bill.paidAmount || 0) > 0 ? <div className="bill-math-row"><span>Already paid</span><strong>{money(bill.paidAmount)}</strong></div> : null}
      <div className="bill-math-row bill-math-result"><span>Remaining balance</span><strong>{money(remaining)}</strong></div>
    </div>
    <div className="settle-options">
      <button type="button" className={`settle-option${mode === "full" ? " is-selected" : ""}`} onClick={() => { setMode("full"); setError(""); }}>
        <strong>Full payment</strong>
        <small>Pay {money(remaining)} — clears due to ₹0</small>
      </button>
      <button type="button" className={`settle-option${mode === "partial" ? " is-selected" : ""}`} onClick={() => { setMode("partial"); setError(""); }}>
        <strong>Half / partial payment</strong>
        <small>Enter amount paid; leftover stays in previous due</small>
      </button>
    </div>
    {mode === "partial" ? <div className="field">
      <label htmlFor="settle-amount">Amount received (INR)</label>
      <input id="settle-amount" type="number" min="0.01" max={remaining} step="0.01" value={paidAmount} onChange={(event) => setPaidAmount(event.target.value)} required autoFocus />
      <span className="field-help">You can pay half ({money(remaining / 2)}) or any custom amount up to {money(remaining)}.</span>
    </div> : null}
    <div className="bill-live">
      <div><span>After this payment</span><small>{leftover > 0 ? "Leftover goes automatically into next bill's Previous due" : "Bill will be marked fully paid"}</small></div>
      <div className="bill-live-total"><strong>{money(leftover)}</strong><small>Remaining due</small></div>
    </div>
    {error ? <p className="form-error" role="alert">{error}</p> : null}
    <div className="form-actions"><Button type="button" onClick={onCancel}>Cancel</Button><Button type="submit" variant="primary" disabled={busy}>{busy ? "Saving…" : mode === "full" ? "Mark full paid" : "Record partial payment"}</Button></div>
  </form>;
}

function BillPreview({ bill, onExport, onEdit, onDelete, onSettle, busy }) {
  const extraCharge = Number(bill.extraCharge || 0);
  const previousDue = Number(bill.previousDue || 0);
  const paidAmount = Number(bill.paidAmount || 0);
  const isPartial = bill.status === "Partially paid" && paidAmount > 0;
  const displayTotal = isPartial ? Math.max(0, Number(bill.total || 0) - paidAmount) : Number(bill.total || 0);
  return <>
    <article className="bill-paper bill-slip">
      <div className="bill-paper-head"><div><div className="bill-brand">meter<span>mate</span></div><div className="bill-brand-note">BILL #MM-{String(bill.id).slice(-6).toUpperCase()}</div></div><StatusBadge status={bill.status} /></div>
      <div className="bill-title-row"><div><small className="bill-kicker">SHOP / TENANT</small><h3>{bill.tenantName}</h3><p>{bill.propertyName}{bill.unit ? ` · ${bill.unit}` : ""}</p></div><div className="bill-tenant"><small>DATE</small><strong>{formatDate(bill.date)}</strong></div></div>
      <div className="bill-math-box">
        <div className="bill-math-row"><span>Latest reading</span><strong>{number(bill.present)} units</strong></div>
        <div className="bill-math-row"><span>− Previous reading</span><strong>{number(bill.previous)} units</strong></div>
        <div className="bill-math-row bill-math-result"><span>Units used</span><strong>{number(bill.units)} units</strong></div>
      </div>
      <div className="bill-calc-list">
        <div className="bill-calc-row"><div><strong>Electricity charge</strong><small>{number(bill.units)} units × {money(bill.rate)} / unit</small></div><span>{money(bill.energyCharge)}</span></div>
        {previousDue > 0 ? <div className="bill-calc-row"><div><strong>+ Previous due</strong><small>Pending unpaid balance</small></div><span>{money(previousDue)}</span></div> : null}
        {extraCharge > 0 ? <div className="bill-calc-row"><div><strong>+ Add-on charge</strong><small>{bill.extraChargeNote || "Penalty / extra charge"}</small></div><span>{money(extraCharge)}</span></div> : null}
        {isPartial ? <div className="bill-calc-row"><div><strong>− Paid so far</strong><small>Out of {money(bill.total)} total</small></div><span>{money(paidAmount)}</span></div> : null}
      </div>
      <div className="bill-total-banner"><span>{isPartial ? "Balance Due" : "Total Amount"}</span><strong>{money(displayTotal)}</strong></div>
      <div className="bill-note">{bill.status === "Paid" ? "Payment recorded. Thank you." : isPartial ? "Partial payment recorded. Remaining balance carries forward." : "Please pay the total amount shown above."} · Generated with MeterMate.</div>
    </article>
    <div className="preview-actions split-actions">
      <span>
        {bill.status === "Outstanding" ? <Button size="sm" disabled={busy} onClick={onEdit}><Pencil size={14} />Edit</Button> : null}
        {bill.status === "Outstanding" || bill.status === "Partially paid" ? <Button size="sm" disabled={busy} onClick={onSettle}><Check size={14} />Settle</Button> : null}
        <Button size="sm" variant="danger" disabled={busy} onClick={onDelete}>Delete</Button>
      </span>
      <span>
        <Button size="sm" disabled={busy} onClick={() => onExport("png")}><Download size={14} />Image</Button>
        <Button size="sm" variant="primary" disabled={busy} onClick={() => onExport("pdf")}><Download size={14} />PDF</Button>
      </span>
    </div>
  </>;
}

export default function App() {
  const [data, setData] = useState(defaultData);
  const [authenticated, setAuthenticated] = useState(Boolean(getAuthToken()));
  const [loading, setLoading] = useState(Boolean(getAuthToken()));
  const [loadError, setLoadError] = useState("");
  const [page, setPage] = useState("overview");
  const [activePropertyId, setActivePropertyId] = useState(null);
  const [activeTenantId, setActiveTenantId] = useState(null);
  const [search, setSearch] = useState("");
  const [modal, setModal] = useState(null);
  const [busy, setBusy] = useState(false);
  const [theme, setTheme] = useState(safeTheme);
  const [legacyBackup, setLegacyBackup] = useState(null);
  const [importStrategy, setImportStrategy] = useState("merge");
  const [toast, setToast] = useState(null);
  const toastTimer = useRef(null);

  const refresh = useCallback(async () => {
    const result = await api("/bootstrap");
    setData(result);
    setAuthenticated(true);
    setLoadError("");
    return result;
  }, []);

  useEffect(() => {
    onUnauthorized(() => {
      setAuthenticated(false);
      setData(defaultData);
      setModal(null);
      setPage("overview");
    });
  }, []);

  useEffect(() => {
    if (!getAuthToken()) {
      setAuthenticated(false);
      setLoading(false);
      return;
    }
    refresh().catch((error) => {
      if (!getAuthToken()) setAuthenticated(false);
      else setLoadError(error.message);
    }).finally(() => setLoading(false));
  }, [refresh]);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem("metermate-theme", theme); } catch { /* Theme preference is best-effort. */ }
  }, [theme]);
  useEffect(() => {
    try {
      if (localStorage.getItem(MIGRATED_KEY)) return;
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return;
      const parsed = JSON.parse(raw);
      const backup = { version: 1, exportedAt: new Date().toISOString(), ...parsed };
      if (isValidBackup(backup) && (backup.properties.length || backup.tenants.length || backup.bills.length)) setLegacyBackup(backup);
    } catch { /* Do not alter an unreadable browser record. */ }
  }, []);
  useEffect(() => () => window.clearTimeout(toastTimer.current), []);

  const notify = (message, isError = false) => {
    setToast({ message, isError });
    window.clearTimeout(toastTimer.current);
    toastTimer.current = window.setTimeout(() => setToast(null), 3600);
  };
  const safely = async (operation, successMessage) => {
    setBusy(true);
    try {
      const result = await operation();
      await refresh();
      if (successMessage) notify(successMessage);
      return result;
    } catch (error) {
      notify(error.message || "That action could not be completed.", true);
      return null;
    } finally { setBusy(false); }
  };
  const handleAuthenticated = async () => {
    setLoading(true);
    try {
      await refresh();
      setPage("overview");
    } finally {
      setLoading(false);
    }
  };
  const signOut = async () => {
    try { await api("/auth/logout", { method: "POST" }); } catch { /* Ignore logout network failures. */ }
    setAuthToken("");
    setAuthenticated(false);
    setData(defaultData);
    setModal(null);
    setPage("overview");
  };

  const openPage = (nextPage) => { setSearch(""); setPage(nextPage); };
  const openProperty = (propertyId) => { setActivePropertyId(propertyId); setPage("property"); };
  const openTenant = (tenantId) => { setActiveTenantId(tenantId); setPage("tenant"); };
  const activeProperty = data.properties.find((item) => item.id === activePropertyId);
  const activeTenant = data.tenants.find((item) => item.id === activeTenantId);
  const monthKey = localISODate().slice(0, 7);
  const monthCharges = data.bills.filter((bill) => String(bill.date).startsWith(monthKey)).reduce((sum, bill) => sum + Number(bill.energyCharge || 0), 0);
  const openBill = (bill) => setModal({ type: "billPreview", bill });

  const saveProperty = async (payload) => {
    const property = modal.property;
    const result = await safely(() => api(property ? `/properties/${encodeURIComponent(property.id)}` : "/properties", { method: property ? "PATCH" : "POST", body: payload }), property ? "Property updated." : "Property saved.");
    if (result) setModal(null);
  };
  const removeProperty = async (property) => {
    const attached = data.tenants.filter((tenant) => tenant.propertyId === property.id).length;
    if (attached) { notify(`Move or delete its ${attached} tenant${attached === 1 ? "" : "s"} before removing this property.`, true); return; }
    if (!window.confirm(`Delete ${property.name}? Historical bills will remain in bill history.`)) return;
    const result = await safely(() => api(`/properties/${encodeURIComponent(property.id)}`, { method: "DELETE" }), "Property deleted.");
    if (result) { setModal(null); if (activePropertyId === property.id) setPage("overview"); }
  };
  const saveTenant = async (payload) => {
    const tenant = modal.tenant;
    const result = await safely(() => api(tenant ? `/tenants/${encodeURIComponent(tenant.id)}` : "/tenants", { method: tenant ? "PATCH" : "POST", body: payload }), tenant ? "Tenant updated." : "Tenant saved.");
    if (result) setModal(null);
  };
  const removeTenant = async (tenant) => {
    const due = Number(tenant.outstandingDue) || 0;
    const warning = due ? ` Their ${money(due)} balance will no longer appear in the current outstanding total.` : "";
    if (!window.confirm(`Delete ${tenant.name}? Historical bills will be retained for reference.${warning}`)) return;
    const result = await safely(() => api(`/tenants/${encodeURIComponent(tenant.id)}`, { method: "DELETE" }), "Tenant deleted; bill history was kept.");
    if (result) { setModal(null); if (activeTenantId === tenant.id) setPage("tenants"); }
  };
  const saveBill = async (payload) => {
    const editingBill = modal.bill;
    const bill = await safely(
      () => api(editingBill ? `/bills/${encodeURIComponent(editingBill.id)}` : "/bills", { method: editingBill ? "PATCH" : "POST", body: payload }),
      editingBill ? "Bill updated." : "Bill saved. Download a PDF or image whenever you're ready."
    );
    if (bill) { setModal(null); setModal({ type: "billPreview", bill }); }
  };
  const removeBill = async (bill) => {
    if (!window.confirm(`Delete ${bill.tenantName}'s bill of ${money(bill.total)} from ${formatDate(bill.date)}?`)) return;
    const result = await safely(() => api(`/bills/${encodeURIComponent(bill.id)}`, { method: "DELETE" }), "Bill deleted.");
    if (result) setModal(null);
  };
  const settleBill = async (bill, payload) => {
    const updated = await safely(
      () => api(`/bills/${encodeURIComponent(bill.id)}/settle`, { method: "POST", body: payload }),
      payload.mode === "full" ? "Bill marked as fully paid." : "Partial payment recorded; remaining due saved."
    );
    if (updated) setModal(null);
  };
  const saveRate = async (event) => {
    event.preventDefault();
    const rate = Number(new FormData(event.currentTarget).get("rate"));
    if (!Number.isFinite(rate) || rate < 0) { notify("Enter a valid rate of zero or more.", true); return; }
    await safely(() => api("/settings", { method: "PATCH", body: { rate } }), "Your per-unit rate has been updated.");
  };
  const downloadBackup = () => {
    const backup = { version: 1, exportedAt: new Date().toISOString(), properties: data.properties, tenants: data.tenants, bills: data.bills, rate: data.rate };
    const blob = new Blob([JSON.stringify(backup, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a"); anchor.href = url; anchor.download = `metermate-backup-${localISODate()}.json`;
    document.body.append(anchor); anchor.click(); anchor.remove(); window.setTimeout(() => URL.revokeObjectURL(url), 1500);
    notify("Your backup has been downloaded.");
  };
  const importBackup = async (backup, strategy = importStrategy, legacy = false) => {
    if (!isValidBackup(backup)) { notify("This file is not a valid MeterMate data backup.", true); return; }
    if (strategy === "replace" && !window.confirm("Replace all properties, tenants, settings and bills in your account with this backup? This cannot be undone.")) return;
    const result = await safely(() => api("/backup/import", { method: "POST", body: { backup, strategy, confirmReplace: strategy === "replace" } }));
    if (!result) return;
    setModal(null);
    if (legacy) {
      setLegacyBackup(null);
      try { localStorage.setItem(MIGRATED_KEY, new Date().toISOString()); } catch { /* Keep the import outcome even if marker storage is blocked. */ }
    }
    notify(`Imported ${result.propertiesImported} properties, ${result.tenantsImported} tenants and ${result.billsImported} bills${result.duplicatesSkipped ? `; skipped ${result.duplicatesSkipped} duplicate records` : ""}.`);
  };
  const readBackupFile = async (event) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    try { await importBackup(JSON.parse(await file.text())); }
    catch (error) { notify(error.message || "Could not read that backup file.", true); }
  };
  const doExport = async (bill, format) => {
    try { await exportBill(bill, format); notify(`Bill downloaded as ${format.toUpperCase()}.`); }
    catch (error) { notify(error.message || "Could not export this bill.", true); }
  };

  if (loading) return <main className="startup-screen"><span className="brand-mark"><Zap size={22} /></span><strong>Opening your billing workspace…</strong></main>;
  if (!authenticated) return <AuthScreen onAuthenticated={handleAuthenticated} theme={theme} onToggleTheme={() => setTheme((v) => v === "light" ? "dark" : "light")} />;
  if (loadError) return <main className="startup-screen"><span className="brand-mark"><Zap size={22} /></span><h1>MeterMate couldn't connect to MySQL</h1><p>{loadError}</p><Button variant="primary" onClick={() => { setLoading(true); refresh().catch((error) => setLoadError(error.message)).finally(() => setLoading(false)); }}>Retry connection</Button></main>;

  const heading = (eyebrow, title, description, action) => <PageHeading eyebrow={eyebrow} title={title} description={description} action={action} />;
  const propertyCard = (property) => {
    const tenants = data.tenants.filter((tenant) => tenant.propertyId === property.id);
    const due = tenants.reduce((sum, tenant) => sum + Number(tenant.outstandingDue || 0), 0);
    return <article className="property-card" key={property.id}>
      <div className="property-card-top"><div className="property-title"><span className="property-symbol"><Building2 size={18} /></span><div><h3>{property.name}</h3><p>{property.address || property.meterLabel || "Address not added"}</p></div></div><IconButton label={`Edit ${property.name}`} onClick={() => setModal({ type: "property", property })}><Pencil size={14} /></IconButton></div>
      <div className="property-meta"><span>{tenants.length} {tenants.length === 1 ? "tenant" : "tenants"}</span><span className="meta-dot" /><span>{money(due)} due</span></div>
      <div className="tenant-chip-list"><div className="tenant-stack">{tenants.slice(0, 4).map((tenant) => <span key={tenant.id} className="tenant-avatar" title={tenant.name}>{initials(tenant.name)}</span>)}<span className="tenant-more">{tenants.length ? `${tenants.length} tenant${tenants.length === 1 ? "" : "s"}` : "No tenants yet"}</span></div><button className="card-link" type="button" onClick={() => openProperty(property.id)}>View details <ArrowRight size={13} /></button></div>
    </article>;
  };

  const billTable = (bills) => <div className="table-wrap"><table className="data-table bill-history-table"><thead><tr><th>Tenant / property</th><th>Bill date</th><th>Meter usage</th><th>Total / paid</th><th>Payment</th><th>Actions</th></tr></thead><tbody>{bills.map((bill) => {
    const canSettle = bill.status === "Outstanding" || bill.status === "Partially paid";
    const tenantExists = data.tenants.some((t) => t.id === bill.tenantId);
    return <tr key={bill.id}>
      <td>
        {tenantExists
          ? <button type="button" className="tenant-link" onClick={() => openTenant(bill.tenantId)}>{bill.tenantName}</button>
          : <div className="table-main">{bill.tenantName}</div>}
        <div className="table-sub">{bill.propertyName}</div>
      </td>
      <td>{formatDate(bill.date)}</td>
      <td>{number(bill.units)} units</td>
      <td>
        <div className="table-main">{money(bill.total)}</div>
        {bill.status === "Partially paid" ? <div className="table-sub">Paid {money(bill.paidAmount)} · Left {money(bill.remainingDue)}</div> : null}
      </td>
      <td><StatusBadge status={bill.status} /></td>
      <td><div className="table-actions">
        <button className="table-action" type="button" onClick={() => openBill(bill)}>View</button>
        {bill.status === "Outstanding" ? <button className="table-action" type="button" onClick={() => setModal({ type: "bill", bill })}>Edit</button> : null}
        {canSettle ? <button className="table-action" type="button" onClick={() => setModal({ type: "settle", bill })}>Settle</button> : null}
        <button className="table-action danger-action" type="button" onClick={() => removeBill(bill)}>Delete</button>
      </div></td>
    </tr>;
  })}</tbody></table></div>;

  const tenantRows = (tenants) => tenants.length ? <div className="table-wrap"><table className="data-table"><thead><tr><th>Tenant</th><th>Property</th><th>Last meter reading</th><th>Balance due</th><th>Actions</th></tr></thead><tbody>{tenants.map((tenant) => <tr key={tenant.id}><td><button type="button" className="tenant-link" onClick={() => openTenant(tenant.id)}>{tenant.name}</button><div className="table-sub">{tenant.unit || "Tenant"}{tenant.phone ? ` · ${tenant.phone}` : ""}</div></td><td>{data.properties.find((item) => item.id === tenant.propertyId)?.name || "Property removed"}</td><td>{number(tenant.lastReading ?? tenant.startReading)} units</td><td className="table-main">{money(tenant.outstandingDue)}</td><td><div className="table-actions"><button className="table-action" type="button" onClick={() => openTenant(tenant.id)}>Bills</button><button className="table-action" type="button" onClick={() => setModal({ type: "bill", tenantId: tenant.id })}>Create bill</button><button className="table-action" type="button" onClick={() => setModal({ type: "tenant", tenant })}>Edit</button><button className="table-action danger-action" type="button" onClick={() => removeTenant(tenant)}>Delete</button></div></td></tr>)}</tbody></table></div> : <div className="empty-inline">No tenants match your search yet.</div>;

  let content;
  if (page === "overview") {
    const newBill = data.tenants.length ? <Button variant="primary" onClick={() => setModal({ type: "bill" })}><Plus size={15} />Create a bill</Button> : <Button variant="primary" disabled={!data.properties.length} onClick={() => setModal({ type: "tenant" })}><Plus size={15} />Add a tenant</Button>;
    const recent = data.bills.slice(0, 5);
    content = <>
      {heading("YOUR RENTAL WORKSPACE", "A clearer view of your meters.", "Keep every reading, tenant and electricity bill in one place.", newBill)}
      <section className="welcome-row"><div className="welcome-copy"><span className="welcome-mark"><Zap size={24} /></span><div><h2>Your billing, without the back-and-forth.</h2><p>Record a reading once. Get a bill your tenant can understand.</p></div></div><div className="welcome-stat"><strong>{money(data.rate)}</strong><span>your current rate per unit</span></div></section>
      <section className="stat-grid" aria-label="Portfolio summary"><article className="stat-card"><div className="stat-top"><span className="stat-label">Active tenants</span><span className="stat-icon"><Users size={15} /></span></div><div className="stat-value">{data.tenants.length}</div><div className="stat-note">Across {data.properties.length} {data.properties.length === 1 ? "property" : "properties"}</div></article><article className="stat-card"><div className="stat-top"><span className="stat-label">Usage billed this month</span><span className="stat-icon accent"><Zap size={15} /></span></div><div className="stat-value">{money(monthCharges)}</div><div className="stat-note">Electricity charges before dues</div></article><article className="stat-card"><div className="stat-top"><span className="stat-label">Outstanding balance</span><span className="stat-icon green"><Wallet size={15} /></span></div><div className="stat-value">{money(data.tenants.reduce((sum, tenant) => sum + Number(tenant.outstandingDue || 0), 0))}</div><div className="stat-note">Current saved tenant balances</div></article></section>
      <section><div className="section-heading"><div><h2>Your properties</h2><p>All your rental spaces, neatly together.</p></div><button className="section-link" type="button" onClick={() => setModal({ type: "property" })}>+ Add property</button></div>{data.properties.length ? <div className="properties-grid">{data.properties.map(propertyCard)}</div> : <EmptyState title="Start with your first property" text="Add a property, then add its tenants. You can record readings and create a clear bill for each one." action={<Button variant="primary" size="sm" onClick={() => setModal({ type: "property" })}><Plus size={14} />Add a property</Button>} />}</section>
      <section className="panel recent-panel"><div className="panel-header"><div><h2>Recent bills</h2><p>The latest readings and amounts you've recorded.</p></div><button className="section-link" type="button" onClick={() => openPage("bills")}>View all</button></div>{recent.length ? <div className="recent-list">{recent.map((bill) => <div className="recent-row" key={bill.id}><div><div className="recent-primary">{bill.tenantName}</div><div className="recent-secondary">{bill.propertyName} · {formatDate(bill.date)}</div></div><div>{number(bill.units)} units</div><StatusBadge status={bill.status} /><div className="recent-money">{money(bill.total)}</div></div>)}</div> : <div className="empty-inline recent-empty">Your generated bills will show up here.</div>}</section>
    </>;
  } else if (page === "tenants") {
    const tenantAction = data.properties.length ? <Button variant="primary" onClick={() => setModal({ type: "tenant" })}><Plus size={15} />Add tenant</Button> : <Button variant="primary" onClick={() => setModal({ type: "property" })}><Plus size={15} />Add property first</Button>;
    const filtered = data.tenants.filter((tenant) => `${tenant.name} ${tenant.unit || ""} ${data.properties.find((property) => property.id === tenant.propertyId)?.name || ""}`.toLowerCase().includes(search.toLowerCase()));
    content = <>{heading("PEOPLE & METERS", "Your tenants", "Click any tenant to see their full profile and bill history.", tenantAction)}<section className="panel"><div className="filter-bar"><span>{data.tenants.length} saved {data.tenants.length === 1 ? "tenant" : "tenants"}</span><label className="search-field"><Search size={14} /><input type="search" placeholder="Search tenants or properties" aria-label="Search tenants or properties" value={search} onChange={(event) => setSearch(event.target.value)} /></label></div>{data.tenants.length ? tenantRows(filtered) : <EmptyState title="No tenants added yet" text="Add a property before creating its tenant record. A tenant's latest bill keeps their meter reading up to date." action={<Button variant="primary" size="sm" disabled={!data.properties.length} onClick={() => setModal(data.properties.length ? { type: "tenant" } : { type: "property" })}><Plus size={14} />{data.properties.length ? "Add your first tenant" : "Add a property"}</Button>} />}</section></>;
  } else if (page === "tenant") {
    const tenant = activeTenant;
    const tenantBills = tenant ? data.bills.filter((bill) => bill.tenantId === tenant.id) : [];
    const totalBilled = tenantBills.reduce((sum, bill) => sum + Number(bill.energyCharge || 0) + Number(bill.extraCharge || 0), 0);
    const totalPaid = tenantBills.reduce((sum, bill) => sum + Number(bill.paidAmount || 0), 0);
    content = tenant ? <>
      <button type="button" className="back-link" onClick={() => openPage("tenants")}><ArrowLeft size={14} />Back to all tenants</button>
      {heading("TENANT PROFILE", tenant.name, `${tenant.propertyName || "Property"}${tenant.unit ? ` · ${tenant.unit}` : ""}${tenant.phone ? ` · ${tenant.phone}` : ""}`, <>
        <Button onClick={() => setModal({ type: "tenant", tenant })}><Pencil size={14} />Edit tenant</Button>
        <Button variant="primary" onClick={() => setModal({ type: "bill", tenantId: tenant.id })}><Plus size={14} />Create a bill</Button>
      </>)}
      <div className="detail-banner">
        <div><h2>Last meter reading: {number(tenant.lastReading ?? tenant.startReading)} units</h2><p>{tenantBills.length} {tenantBills.length === 1 ? "bill" : "bills"} recorded for {tenant.name}</p></div>
        <div className="detail-total"><strong>{money(tenant.outstandingDue)}</strong><p>Current balance due</p></div>
      </div>
      <section className="stat-grid">
        <article className="stat-card"><div className="stat-top"><span className="stat-label">Total bills</span><span className="stat-icon"><FileText size={15} /></span></div><div className="stat-value">{tenantBills.length}</div><div className="stat-note">Saved for this tenant</div></article>
        <article className="stat-card"><div className="stat-top"><span className="stat-label">Total charges</span><span className="stat-icon accent"><Zap size={15} /></span></div><div className="stat-value">{money(totalBilled)}</div><div className="stat-note">Energy + add-on charges</div></article>
        <article className="stat-card"><div className="stat-top"><span className="stat-label">Total paid</span><span className="stat-icon green"><Wallet size={15} /></span></div><div className="stat-value">{money(totalPaid)}</div><div className="stat-note">Collected across bills</div></article>
      </section>
      <section className="panel">
        <div className="panel-header"><div><h2>Bills for {tenant.name}</h2><p>View, edit, settle (full or partial), or delete any bill below.</p></div></div>
        {tenantBills.length ? billTable(tenantBills) : <EmptyState title="No bills yet for this tenant" text="Create the first electricity bill for this tenant to start tracking readings and payments." action={<Button variant="primary" size="sm" onClick={() => setModal({ type: "bill", tenantId: tenant.id })}><Plus size={14} />Create a bill</Button>} />}
      </section>
    </> : <EmptyState title="Tenant not found" text="They may have been removed." action={<Button onClick={() => openPage("tenants")}>Back to tenants</Button>} />;
  } else if (page === "bills") {
    const billRows = data.bills.length ? billTable(data.bills) : <EmptyState title="Your bill history starts here" text="Create a bill when you have a tenant and a meter reading. Every bill is saved here for reference." action={data.tenants.length ? <Button variant="primary" size="sm" onClick={() => setModal({ type: "bill" })}><Plus size={14} />Create a bill</Button> : <Button variant="primary" size="sm" onClick={() => setModal({ type: data.properties.length ? "tenant" : "property" })}><Plus size={14} />Add {data.properties.length ? "a tenant" : "a property"}</Button>} />;
    content = <>{heading("READINGS & RECORDS", "Bill history", "Every generated bill, along with its readings, dues and payment status.", data.tenants.length ? <Button variant="primary" onClick={() => setModal({ type: "bill" })}><Plus size={15} />Create a bill</Button> : null)}<section className="panel">{data.bills.length ? <div className="panel-header"><div><h2>All bills</h2><p>{data.bills.length} {data.bills.length === 1 ? "bill" : "bills"} saved in your MeterMate account</p></div></div> : null}{billRows}</section></>;
  } else if (page === "settings") {
    content = <>{heading("APP PREFERENCES", "Settings", "Adjust your unit rate and keep a safe copy of your records.")}
      {legacyBackup ? <div className="migration-callout"><div><strong>Previous browser records found</strong><p>Import this browser's older MeterMate data into MySQL. The original local copy will be left untouched.</p></div><Button variant="primary" size="sm" disabled={busy} onClick={() => importBackup(legacyBackup, "merge", true)}><Download size={14} />Import legacy data</Button></div> : null}
      <div className="settings-layout"><section className="panel settings-card"><h2>Electricity rate</h2><p>This amount is charged for each unit consumed. Each new bill saves the rate used at the time it was created.</p><form onSubmit={saveRate}><div className="field"><label htmlFor="unit-rate">Price per unit (INR)</label><input id="unit-rate" name="rate" type="number" min="0" step="0.01" defaultValue={data.rate} required /><span className="field-help">Example: at ₹13 per unit, 80 units of usage costs ₹1,040 before any previous due.</span></div><div className="form-actions"><Button type="submit" variant="primary" disabled={busy}>Save rate</Button></div></form><div className="rate-display"><span>Currently applied to new bills</span><strong>{money(data.rate)} <small>per unit</small></strong></div></section>
        <section className="panel settings-card"><h2>Data & privacy</h2><p>Properties, tenants, readings and bill history are saved privately under your account in MySQL. Export a backup before changing environments or restoring records.</p><div className="backup-actions"><Button size="sm" onClick={downloadBackup}><Download size={14} />Download backup</Button><label className="button button-secondary button-sm file-button" htmlFor="backup-file">Restore / import JSON<input id="backup-file" type="file" accept="application/json,.json" onChange={readBackupFile} hidden /></label></div><div className="field import-mode"><label htmlFor="import-strategy">Import behavior</label><select id="import-strategy" value={importStrategy} onChange={(event) => setImportStrategy(event.target.value)}><option value="merge">Merge new record IDs (recommended)</option><option value="replace">Replace all account records</option></select><span className="field-help">Merge skips existing IDs. Replace asks for confirmation and replaces all records in your account.</span></div><div className="privacy-note">Signed in as <strong>{data.user?.name}</strong> ({data.user?.email}). Only your account can view or edit these properties, tenants, and bills.</div></section></div>
    </>;
  } else {
    const property = activeProperty;
    const tenants = property ? data.tenants.filter((tenant) => tenant.propertyId === property.id) : [];
    const due = tenants.reduce((sum, tenant) => sum + Number(tenant.outstandingDue || 0), 0);
    content = property ? <>{heading("PROPERTY DETAILS", property.name, property.address || property.meterLabel || "Manage tenants and meter readings for this property.", <><Button onClick={() => setModal({ type: "property", property })}><Pencil size={14} />Edit property</Button><Button variant="primary" onClick={() => setModal({ type: "tenant", propertyId: property.id })}><Plus size={14} />Add tenant</Button></>)}<div className="detail-banner"><div><h2>{property.name}</h2><p>{property.address || "Address not added"}{property.meterLabel ? ` · Meter ${property.meterLabel}` : ""}</p></div><div className="detail-total"><strong>{money(due)}</strong><p>Total due</p></div></div><section className="panel"><div className="panel-header"><div><h2>Tenants at this property</h2><p>{tenants.length} {tenants.length === 1 ? "tenant" : "tenants"} · Current rate {money(data.rate)} / unit</p></div></div>{tenants.length ? tenantRows(tenants) : <EmptyState title="No tenants here yet" text="Add a tenant to start recording meter readings and creating bills." action={<Button variant="primary" size="sm" onClick={() => setModal({ type: "tenant", propertyId: property.id })}><Plus size={14} />Add a tenant</Button>} />}</section></> : <EmptyState title="Property not found" text="It may have been removed." action={<Button onClick={() => setPage("overview")}>Back to overview</Button>} />;
  }

  const nav = [{ id: "overview", label: "Overview", icon: LayoutDashboard }, { id: "tenants", label: "Tenants", icon: Users, count: data.tenants.length }, { id: "bills", label: "Bill history", icon: FileText }, { id: "settings", label: "Settings", icon: Settings }];
  const pageTitle = page === "property" ? "Property details" : page === "tenant" ? (activeTenant?.name || "Tenant profile") : nav.find((item) => item.id === page)?.label || "Overview";

  return <div className="app-shell">
    <aside className="sidebar" aria-label="Main navigation">
      <button className="brand" type="button" onClick={() => openPage("overview")} aria-label="MeterMate home"><span className="brand-mark"><Zap size={24} fill="currentColor" /></span><span className="brand-copy"><strong>meter<span>mate</span></strong><small>PROPERTY UTILITIES</small></span></button>
      <div className="nav-caption">WORKSPACE</div>
      <nav className="primary-nav" aria-label="Workspace">{nav.map(({ id, label, icon: Symbol, count }) => <button type="button" key={id} className={`nav-link${page === id || (page === "tenant" && id === "tenants") ? " is-active" : ""}`} onClick={() => openPage(id)}><span className="nav-icon"><Symbol size={16} /></span><span>{label}</span>{count !== undefined ? <span className="nav-count">{count}</span> : null}</button>)}</nav>
      <section className="sidebar-section"><div className="sidebar-section-heading"><span>YOUR PROPERTIES</span><IconButton label="Add property" onClick={() => setModal({ type: "property" })}><Plus size={16} /></IconButton></div><div className="sidebar-properties">{data.properties.map((property) => <button key={property.id} className={`property-nav-link${page === "property" && property.id === activePropertyId ? " is-selected" : ""}`} type="button" onClick={() => openProperty(property.id)}><span className="property-dot" /><span>{property.name}</span></button>)}{!data.properties.length ? <div className="empty-inline">Your properties will appear here.</div> : null}</div><button className="sidebar-create" type="button" onClick={() => setModal({ type: "property" })}><span>+</span> Add a property</button></section>
      <div className="sidebar-bottom"><span className="privacy-dot" /><div><strong>{data.user?.name || "Signed in"}</strong><small>{data.user?.email || "MySQL synced"}</small></div></div>
    </aside>
    <div className="main-area">
      <header className="topbar"><div className="breadcrumbs"><span>Workspace</span><ChevronRight size={13} /><strong>{pageTitle}</strong></div><div className="topbar-right"><span className="today-label">{new Date().toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "long", year: "numeric" })}</span><button className="theme-toggle" type="button" onClick={() => setTheme((value) => value === "light" ? "dark" : "light")} aria-label={`Switch to ${theme === "light" ? "dark" : "light"} mode`} title={`Switch to ${theme === "light" ? "dark" : "light"} mode`}>{theme === "light" ? <Moon size={16} /> : <Sun size={16} />}<span>{theme === "light" ? "Night" : "Day"}</span></button><button className="theme-toggle" type="button" onClick={signOut} title="Sign out"><LogOut size={15} /><span>Sign out</span></button><span className="topbar-avatar" aria-label={data.user?.name || "MeterMate workspace"} title={data.user?.name}>{initials(data.user?.name || "M")}</span></div></header>
      <main className="page-content" key={`${page}-${activePropertyId || ""}-${activeTenantId || ""}`} tabIndex={-1}>{content}</main>
      <footer className="page-footer"><span>MeterMate · {new Date().getFullYear()}</span><span>Simple bills. Clear numbers.</span></footer>
    </div>
    {modal?.type === "property" ? <Modal title={modal.property ? "Edit property" : "Add a property"} description="Keep the property name, address and meter label together." onClose={() => setModal(null)}><PropertyForm property={modal.property} busy={busy} onSave={saveProperty} onDelete={() => modal.property && removeProperty(modal.property)} onCancel={() => setModal(null)} /></Modal> : null}
    {modal?.type === "tenant" ? <Modal title={modal.tenant ? "Edit tenant" : "Add a tenant"} description="Link a tenant to a property and save their current meter reading." onClose={() => setModal(null)}><TenantForm tenant={modal.tenant} properties={data.properties} propertyId={modal.propertyId} busy={busy} onSave={saveTenant} onDelete={() => modal.tenant && removeTenant(modal.tenant)} onCancel={() => setModal(null)} /></Modal> : null}
    {modal?.type === "bill" ? <Modal title={modal.bill ? "Edit electricity bill" : "Create an electricity bill"} description={modal.bill ? "Fix any reading, date, or add-on amount on this bill." : "Enter the latest reading. Your current per-unit rate is applied automatically."} onClose={() => setModal(null)} wide><BillForm tenants={data.tenants} rate={data.rate} preferredTenantId={modal.tenantId} bill={modal.bill} busy={busy} onSave={saveBill} onDelete={() => modal.bill && removeBill(modal.bill)} onCancel={() => setModal(null)} /></Modal> : null}
    {modal?.type === "settle" ? <Modal title="Settle bill" description="Record full payment or partial/half payment. Leftover balance carries into Previous due." onClose={() => setModal(null)}><SettleForm bill={modal.bill} busy={busy} onSave={(payload) => settleBill(modal.bill, payload)} onCancel={() => setModal(null)} /></Modal> : null}
    {modal?.type === "billPreview" ? <Modal title="Bill preview" description="A clear, shareable breakdown of this meter reading." onClose={() => setModal(null)} wide><BillPreview bill={modal.bill} onExport={(format) => doExport(modal.bill, format)} onEdit={() => setModal({ type: "bill", bill: modal.bill })} onSettle={() => setModal({ type: "settle", bill: modal.bill })} onDelete={() => removeBill(modal.bill)} busy={busy} /></Modal> : null}
    {toast ? <div className={`toast${toast.isError ? " error" : ""}`} role={toast.isError ? "alert" : "status"}>{toast.isError ? <X size={15} /> : <Check size={15} />}{toast.message}</div> : null}
  </div>;
}
