import {useEffect,useState} from 'react'
import {Bot,MessageSquare,Ticket,BookOpen,LayoutDashboard,Send,Upload,ArrowUpRight,CheckCircle2,AlertCircle,LifeBuoy} from 'lucide-react'

const API='http://127.0.0.1:8000'
export default function App(){
 const [page,setPage]=useState('chat'),[messages,setMessages]=useState([{role:'assistant',content:'Hi! I’m SmartHelp AI. Ask me about fees, academics, the student portal, IT support, or administration.'}])
 const [input,setInput]=useState(''),[busy,setBusy]=useState(false),[tickets,setTickets]=useState([]),[studentName,setStudentName]=useState(''),[studentEmail,setStudentEmail]=useState(''),[lastQuestion,setLastQuestion]=useState('')
 const [notice,setNotice]=useState(''),[uploading,setUploading]=useState(false)
 async function refreshTickets(){try{const r=await fetch(API+'/api/tickets');setTickets(await r.json())}catch{}}
 useEffect(()=>{refreshTickets()},[])
 async function send(){
  const q=input.trim();if(!q||busy)return
  const history=messages.map(m=>({role:m.role,content:m.content}))
  setMessages(m=>[...m,{role:'user',content:q}]);setInput('');setBusy(true);setLastQuestion(q)
  try{
   const r=await fetch(API+'/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:q,history,student_name:studentName,student_email:studentEmail})})
   const data=await r.json();if(!r.ok)throw new Error(data.detail||'Chat request failed')
   setMessages(m=>[...m,{role:'assistant',content:data.answer,sources:data.sources||[],needs_escalation:data.needs_escalation}])
  }catch(e){setMessages(m=>[...m,{role:'assistant',content:'I could not connect to the helpdesk service. Please check that the backend is running. '+e.message,needs_escalation:true}])}
  finally{setBusy(false)}
 }
 async function escalate(){
  const conversation=messages.map(m=>`${m.role.toUpperCase()}: ${m.content}`).join('\n')+`\nUSER: ${lastQuestion}`
  try{
   const r=await fetch(API+'/api/escalate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({conversation,student_name:studentName,student_email:studentEmail})})
   const d=await r.json();if(!r.ok)throw new Error(d.detail||'Escalation failed')
   setMessages(m=>[...m,{role:'assistant',content:`Your issue has been forwarded successfully.\n\nTicket: ${d.ticket_code}\nDepartment: ${d.department}\nCategory: ${d.category}\nPriority: ${d.priority}\nStatus: ${d.status}`}]);setNotice(`Ticket ${d.ticket_code} created`);refreshTickets()
  }catch(e){setNotice(e.message)}
 }
 async function upload(e){
  const file=e.target.files?.[0];if(!file)return
  const form=new FormData();form.append('file',file);setUploading(true)
  try{const r=await fetch(API+'/api/knowledge/upload',{method:'POST',body:form});const d=await r.json();if(!r.ok)throw new Error(d.detail);setNotice(`${d.filename}: ${d.chunks_added} chunks indexed`)}
  catch(err){setNotice(err.message)}finally{setUploading(false);e.target.value=''}
 }
 async function status(id,value){await fetch(`${API}/api/tickets/${id}`,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({status:value})});refreshTickets()}
 return <div className="shell">
  <aside className="sidebar"><div className="brand"><div className="brandIcon"><Bot size={22}/></div><div><b>SmartHelp</b><small>AI SUPPORT DESK</small></div></div>
   <div className="navLabel">WORKSPACE</div>
   <button className={page==='chat'?'nav active':'nav'} onClick={()=>setPage('chat')}><MessageSquare size={18}/> Student chatbot</button>
   <button className={page==='tickets'?'nav active':'nav'} onClick={()=>{setPage('tickets');refreshTickets()}}><Ticket size={18}/> Ticket management</button>
   <button className={page==='knowledge'?'nav active':'nav'} onClick={()=>setPage('knowledge')}><BookOpen size={18}/> Knowledge base</button>
   <div className="sideBottom"><div className="statusDot"/> API connection is local <small>Development workspace</small></div>
  </aside>
  <main className="main">
   <header><div><span className="eyebrow">SMART HELPDESK PLATFORM</span><h1>{page==='chat'?'Student support':page==='tickets'?'Ticket management':'Knowledge base'}</h1></div><div className="userPill"><span className="avatar">S</span><span>Support workspace</span></div></header>
   {notice&&<div className="notice" onClick={()=>setNotice('')}>{notice} <span>×</span></div>}
   {page==='chat'&&<div className="chatLayout">
    <section className="chatPanel"><div className="chatTop"><div className="botAvatar"><Bot/></div><div><b>SmartHelp AI Assistant</b><small><span className="statusDot"/> Online · RAG knowledge assistant</small></div><span className="secure">AI ASSISTANT</span></div>
     <div className="messages">{messages.map((m,i)=><div className={'message '+m.role} key={i}><div className="msgIcon">{m.role==='assistant'?<Bot size={17}/>:<span>Y</span>}</div><div className="bubble"><div className="msgName">{m.role==='assistant'?'SMARTHELP AI':'YOU'}</div>{m.content.split('\n').map((line,j)=><p key={j}>{line}</p>)}{m.sources?.length>0&&<div className="sources">Sources: {m.sources.join(', ')}</div>}{m.needs_escalation&&<button className="escalate" onClick={escalate}><LifeBuoy size={16}/> Escalate to department</button>}</div></div>)}{busy&&<div className="typing">SmartHelp AI is searching the knowledge base…</div>}</div>
     <div className="composer"><textarea value={input} onChange={e=>setInput(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send()}}} placeholder="Describe your issue or ask a question…" rows="2"/><button className="send" onClick={send} disabled={busy||!input.trim()}><Send size={18}/></button><small>AI answers are based on uploaded helpdesk documents. Verify important information with the relevant office.</small></div>
    </section>
    <aside className="rightPanel"><div className="panelCard"><h3>Student details</h3><label>Name (optional)</label><input value={studentName} onChange={e=>setStudentName(e.target.value)} placeholder="Your name"/><label>Email (optional)</label><input value={studentEmail} onChange={e=>setStudentEmail(e.target.value)} placeholder="you@example.com"/></div>
     <div className="panelCard"><h3>How it works</h3><div className="step"><span>1</span><div><b>Ask a question</b><small>Describe your issue in natural language.</small></div></div><div className="step"><span>2</span><div><b>AI searches documents</b><small>RAG retrieves relevant knowledge.</small></div></div><div className="step"><span>3</span><div><b>Escalate if needed</b><small>Unresolved issues go to the right department.</small></div></div></div>
     <div className="tip"><AlertCircle size={18}/><div><b>Need a human?</b><p>Use “Escalate to department” whenever the answer does not solve your issue.</p></div></div>
    </aside>
   </div>}
   {page==='tickets'&&<section className="contentPanel"><div className="sectionHead"><div><h2>Support tickets</h2><p>Review and update escalated student issues.</p></div><button className="refresh" onClick={refreshTickets}>Refresh</button></div><div className="tableWrap"><table><thead><tr><th>TICKET</th><th>CATEGORY</th><th>PRIORITY</th><th>DEPARTMENT</th><th>STATUS</th><th>UPDATE</th></tr></thead><tbody>{tickets.map(t=><tr key={t.id}><td><b>{t.ticket_code}</b><small>{t.student_name||'Student'} · {new Date(t.created_at).toLocaleString()}</small></td><td>{t.category}</td><td><span className={'priority '+t.priority.toLowerCase()}>{t.priority}</span></td><td>{t.department}</td><td>{t.status}</td><td><select value={t.status} onChange={e=>status(t.id,e.target.value)}><option>Open</option><option>In Progress</option><option>Resolved</option><option>Closed</option></select></td></tr>)}</tbody></table>{tickets.length===0&&<div className="empty">No tickets yet. Escalated student issues will appear here.</div>}</div></section>}
   {page==='knowledge'&&<section className="contentPanel"><div className="sectionHead"><div><h2>Knowledge base</h2><p>Upload trusted college documents for RAG retrieval.</p></div></div><div className="uploadBox"><div className="uploadIcon"><Upload size={25}/></div><h3>Add knowledge documents</h3><p>Supported formats: PDF, DOCX, TXT and MD. Documents are split, embedded and indexed in ChromaDB.</p><label className="uploadButton">{uploading?'Uploading…':'Choose a document'}<input type="file" accept=".pdf,.docx,.txt,.md" onChange={upload} disabled={uploading}/></label></div><div className="warning"><AlertCircle size={18}/> Use approved, up-to-date institutional information. Do not upload passwords, bank details, or sensitive student records.</div></section>}
   <footer>SmartHelp AI · RAG + Machine Learning · Local development build</footer>
  </main>
 </div>
}
