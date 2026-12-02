import { useState } from 'react'
import { ArrowRight, BookOpen, Target, X } from 'lucide-react'
import { api } from '../api'

export const dateInput=()=>new Date(Date.now()+30*86400000).toISOString().slice(0,10)
export const d=(v)=>v?new Date(`${v}T00:00:00`).toLocaleDateString('en',{month:'short',day:'numeric'}):'No date'
export function Head({kicker,title,sub,action}){return <div className="page-head"><div><small>{kicker}</small><h1>{title}</h1><p>{sub}</p></div>{action}</div>}
export function Btn({children,icon:Icon,soft=false,...props}){return <button className={`btn ${soft?'soft':''}`} {...props}>{Icon&&<Icon size={16}/>} {children}</button>}
export function BrandMini(){return <div className="brand"><span className="brand-icon">p<i/></span><b>PrepPilot<span>AI</span></b></div>}
export function Empty({icon:Icon=BookOpen,title,children,action}){return <div className="empty"><span><Icon size={22}/></span><b>{title}</b><p>{children}</p>{action}</div>}
export function Stat({icon:Icon,label,value,note,color}){return <div className="stat"><span className={`stat-icon ${color}`}><Icon size={19}/></span><small>{label}</small><strong>{value}</strong><span className="stat-note">{note}</span></div>}
export function CreatePlan({profile,token,refresh,notify,close}){
 const [role,setRole]=useState(profile?.target_role||'Software Engineer'),[deadline,setDeadline]=useState(profile?.deadline||dateInput()),[mins,setMins]=useState(profile?.daily_minutes||60),[busy,setBusy]=useState(false)
 async function submit(e){e.preventDefault();setBusy(true);try{await api('/roadmaps',{token,method:'POST',body:{target_role:role,deadline,daily_minutes:Number(mins),scores:{}}});await refresh();notify('Your roadmap is ready.');close()}catch(e){notify(e.message,'error')}finally{setBusy(false)}}
 return <div className="modal-cover" onClick={close}><form className="modal" onSubmit={submit} onClick={e=>e.stopPropagation()}><button type="button" className="close" onClick={close}><X/></button><small>YOUR PERSONAL PLAN</small><h2>Let’s map out your next steps.</h2><p>We’ll build a study schedule around your goal and the time you have.</p><label>Target role<input required value={role} onChange={e=>setRole(e.target.value)}/></label><div className="two"><label>Target date<input type="date" required value={deadline} min={new Date().toISOString().slice(0,10)} onChange={e=>setDeadline(e.target.value)}/></label><label>Minutes per day<input type="number" min="15" max="720" value={mins} onChange={e=>setMins(e.target.value)}/></label></div><Btn icon={ArrowRight} disabled={busy}>{busy?'Building…':'Create my roadmap'}</Btn></form></div>
}
