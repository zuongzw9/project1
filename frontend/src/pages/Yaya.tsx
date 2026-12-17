import { useState } from 'react'

const labels: Record<string,string> = {
  TEXT: 'Văn bản', REPLY: 'Trả lời', GIFTREPLY: 'Phản hồi quà',
  AUDIO_GIFT_REPLY: 'Phản hồi quà bằng giọng nói', LIVEPUSH: 'Thông báo live',
  IMAGE: 'Ảnh', EXPRESSIMAGE: 'Biểu cảm', AUDIO: 'Âm thanh', VIDEO: 'Video'
}
type Row = { id:string; room:string; kind:string; timestamp:number; sender:string; text:string; quote:string }
const field = 'rounded-lg bg-gray-950 border border-gray-700 p-2 min-w-0'
const fmt = new Intl.DateTimeFormat('vi-VN', {dateStyle:'short', timeStyle:'medium'})
const string = (value:unknown) => typeof value === 'string' ? value : ''

function parse(line:string): Row {
  const r = JSON.parse(line)
  const room = string(r.channelId)
  if (r.schemaVersion !== 1 || !/^\d+$/.test(room) || !string(r.key)
    || !string(r.messageType) || !Number.isSafeInteger(r.sortTime)
    || r.sortTime < 1e12 || r.sortTime > 1e13 || !r.content || typeof r.content !== 'object') throw Error()
  const content = r.content
  const reply = content.replyInfo ?? content.giftReplyInfo
  return {
    id: room + ':' + r.key, room, kind:r.messageType, timestamp:r.sortTime,
    sender:string(r.sender?.name), quote:string(reply?.replyText),
    text:string(content.text) || string(reply?.text) || string(content.livePushInfo?.liveTitle)
  }
}

export default function Yaya() {
  const [rows,setRows] = useState<Row[]>([])
  const [status,setStatus] = useState('')
  const [busy,setBusy] = useState(false)
  const [room,setRoom] = useState('')
  const [kind,setKind] = useState('')
  const [query,setQuery] = useState('')
  const [limit,setLimit] = useState(50)
  function reset() {
    setRoom(''); setKind(''); setQuery(''); setLimit(50)
  }
  async function load(files:File[]) {
    if (!files.length) return
    if (files.reduce((sum,f) => sum + f.size,0) > 25 * 1024 ** 2) {
      setStatus('Mỗi lần chọn tối đa 25 MB.'); return
    }
    setBusy(true)
    const unique = new Map(rows.map(row => [row.id,row]))
    let invalid = 0, duplicates = 0
    try {
      for (const file of files) {
        for (const line of (await file.text()).split(/\r?\n/)) {
          if (!line.trim()) continue
          try {
            const row = parse(line)
            if (unique.has(row.id)) duplicates++
            else unique.set(row.id,row)
          } catch { invalid++ }
        }
      }
      setRows([...unique.values()].sort((a,b) => b.timestamp - a.timestamp))
      setStatus('Đã thêm ' + (unique.size - rows.length) + ' · Trùng ' + duplicates + ' · Dòng không hợp lệ ' + invalid)
      reset()
    } catch { setStatus('Không đọc được tệp. Dữ liệu cũ được giữ nguyên.') }
    finally { setBusy(false) }
  }
  const rooms = new Set(rows.map(r => r.room))
  const scoped = rows.filter(r => !room || r.room === room)
  const counts = new Map<string,number>()
  for (const r of scoped) counts.set(r.kind,(counts.get(r.kind) ?? 0)+1)
  const term = query.trim().toLowerCase()
  const visible = scoped.filter(r => (!kind || kind === r.kind || (kind === 'giftReplies' && ['GIFTREPLY','AUDIO_GIFT_REPLY'].includes(r.kind))) &&
    (!term || [r.text,r.sender,r.quote].some(s => s.toLowerCase().includes(term))))
  const groups = [
    {label:'Tất cả bản ghi',value:scoped.length,filter:''},
    {label:'Tin văn bản',value:counts.get('TEXT') ?? 0,filter:'TEXT'},
    {label:'Thông báo live',value:counts.get('LIVEPUSH') ?? 0,filter:'LIVEPUSH'},
    {label:'Phản hồi quà',value:(counts.get('GIFTREPLY') ?? 0)+(counts.get('AUDIO_GIFT_REPLY') ?? 0),filter:'giftReplies'}
  ]
  return <section className="bg-gray-900 border border-gray-700 p-5 rounded-2xl space-y-4">
    <h2 className="text-xl font-bold">Kho tin nhắn Yaya</h2>
    <p className="text-sm text-gray-300">Chọn một hoặc nhiều tệp .jsonl (tối đa 25 MB mỗi lần). Chỉ đọc trên máy này. Tải lại trang sẽ xóa dữ liệu khỏi màn hình.</p>
    <div className="flex gap-3 flex-wrap items-center">
      <input aria-label="Tệp Yaya" type="file" accept=".jsonl" multiple disabled={busy}
        className="max-w-full file:bg-pink-700 file:text-white file:border-0 file:rounded-lg file:p-2 file:mr-2"
        onChange={e => { const files = Array.from(e.target.files ?? []); e.target.value = ''; void load(files) }}/>
      {rows.length > 0 && <button disabled={busy} className="text-pink-300" onClick={() => {setRows([]);reset();setStatus('')}}>Đóng kho</button>}
    </div>
    <p role="status" className="text-sm text-indigo-200">{busy ? 'Đang đọc…' : status}</p>
    {!!rows.length && <>
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {groups.map(g => <button key={g.label} aria-pressed={kind===g.filter} onClick={() => {setQuery('');setKind(g.filter);setLimit(50)}}
          className={'border rounded-xl p-3 text-left bg-gray-950 '+(kind===g.filter?'border-pink-400':'border-gray-700')}>
          <span className="text-gray-300 text-sm">{g.label}</span>
          <strong className="block text-2xl mt-1">{g.value.toLocaleString('vi-VN')}</strong>
        </button>)}
      </div>
      <div className="grid gap-2 sm:grid-cols-3">
        <select aria-label="Phòng Yaya" className={field} value={room} onChange={e => {setRoom(e.target.value);setKind('');setLimit(50)}}>
          <option value="">Tất cả phòng ({rooms.size})</option>
          {[...rooms].map(id => <option key={id} value={id}>{id}</option>)}
        </select>
        <select aria-label="Loại tin" className={field} value={kind} onChange={e => {setKind(e.target.value);setLimit(50)}}>
          <option value="">Tất cả loại ({scoped.length})</option>
          <option value="giftReplies">Mọi phản hồi quà ({groups[3].value})</option>
          {[...counts].map(([k,n]) => <option key={k} value={k}>{Object.prototype.hasOwnProperty.call(labels,k) ? labels[k] : k} ({n})</option>)}
        </select>
        <input className={field} type="search" aria-label="Tìm tin" placeholder="Tên hoặc nội dung" value={query} onChange={e => {setQuery(e.target.value);setLimit(50)}}/>
      </div>
      <p className="text-xs text-gray-400">Lịch sử theo giờ máy · Tệp đa phương tiện chỉ hiện loại tin. Phản hồi quà không cho biết số quà đã tặng.</p>
      <strong className="block">{visible.length} kết quả</strong>
      <div className="overflow-auto max-h-96 divide-y divide-gray-700" key={JSON.stringify([room,kind,query])}>
        {visible.slice(0,limit).map(r => <article className="py-3 break-words" key={r.id}>
          <div className="text-xs text-gray-400">{fmt.format(r.timestamp)} · {r.room} · <span className="text-pink-300">{Object.prototype.hasOwnProperty.call(labels,r.kind) ? labels[r.kind] : r.kind}</span></div>
          <b>{r.sender}</b>
          {r.quote && <blockquote className="border-l-2 pl-3 text-gray-400">{r.quote}</blockquote>}
          <p className="whitespace-pre-wrap">{r.text}</p>
        </article>)}
        {limit < visible.length && <button className="p-3 text-pink-300" onClick={() => setLimit(limit+50)}>Xem thêm</button>}
      </div>
    </>}
  </section>
}
