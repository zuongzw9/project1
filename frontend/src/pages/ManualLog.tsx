import { useState } from 'react'

type Event = { timestamp: number; room_id: string; live_id: string; msg_id: string; text_original?: string; gift_num?: number; gift_name?: string; ccv?: number; views?: number }

export default function ManualLog() {
  const [rows, setRows] = useState<Event[]>([])
  const [kind, setKind] = useState('ccv')
  const head = rows[0]
  const gifts = rows.filter(r => r.gift_num)
  const readings = rows.filter(r => r.ccv !== undefined)
  const field = 'bg-gray-950 rounded-lg p-3 w-full'
  return <details className="rounded-xl border border-gray-800 p-5 space-y-4">
    <summary className="cursor-pointer font-semibold">Ghi nhận từ điện thoại · Nhập thủ công</summary>
    <p className="text-gray-400 text-sm">Mỗi lần ghi dùng thời gian hiện tại. Chỉ nhập nội dung được phép lưu. Tải tệp trước khi rời trang để giữ dữ liệu.</p>
    <form className="grid sm:grid-cols-2 gap-3" onSubmit={e => {
      e.preventDefault()
      const form = e.currentTarget
      const values = new FormData(form)
      const text = String(values.get('text') ?? '').trim()
      const n = Number(values.get('count'))
      const row = {timestamp: Date.now(), room_id: String(values.get('room')).trim(), live_id: String(values.get('live')).trim(), msg_id: String(rows.length + 1)}
      if (!row.room_id || !row.live_id || ((kind === 'chat' || kind === 'gift') && !text)) return
      const detail = kind === 'chat' ? { text_original: text } : kind === 'gift' ? {gift_name: text, gift_num: n} : kind === 'views' ? {views: n} : {ccv: n}
      setRows([{...row, ...detail}, ...rows])
      for (const key of ['count','text']) {
        const input = form.elements.namedItem(key)
        if (input instanceof HTMLInputElement) input.value = ''
      }
    }}>
      <input name="room" placeholder="Tên hoặc mã phòng" aria-label="Phòng" readOnly={!!head} required className={field}/>
      <input name="live" placeholder="Tên hoặc mã buổi phát" aria-label="Buổi phát" readOnly={!!head} required className={field}/>
      <select className={field} aria-label="Loại dữ liệu" value={kind} onChange={e => setKind(e.target.value)}>
        <option value="ccv">Người đang xem</option><option value="views">Tổng lượt xem</option>
        <option value="gift">Quà mới</option><option value="chat">Tin nhắn</option>
      </select>
      {(kind === 'chat' || kind === 'gift') && <input key={kind} name="text" className={field} required placeholder={kind === 'chat' ? 'Nội dung tin nhắn' : 'Tên quà'}/>}
      {kind !== 'chat' && <input key={'count'+kind} name="count" type="number" min={kind === 'gift' ? 1 : 0} max={1e12} required className={field} placeholder="Số lượng"/>}
      <button className="bg-pink-700 rounded-lg p-3">Ghi nhận</button>
    </form>
    {head && <>
      <p>Quà đã ghi · {gifts.reduce((sum,r) => sum + (r.gift_num ?? 0), 0)} · Lượt xem gần nhất · {rows.find(r => r.views !== undefined)?.views ?? '—'} · Đỉnh người xem đồng thời · {readings.length ? readings.reduce((n,r) => Math.max(n,r.ccv ?? 0),0) : '—'}</p>
      <div className="flex flex-wrap gap-5 text-pink-300">
        <button onClick={() => {
          const data = {room_id: head.room_id, live_id: head.live_id, chat_logs: rows.filter(r => r.text_original), gift_logs: gifts, ccv_metrics: readings, view_metrics: rows.filter(r => r.views !== undefined)}
          const a = document.createElement('a')
          a.href = URL.createObjectURL(new Blob([JSON.stringify(data)], {type:'application/json'}))
          a.download = 'portal48-' + Date.now() + '.json'
          a.click()
          setTimeout(() => URL.revokeObjectURL(a.href), 1000)
        }}>Tải JSON</button>
        <button onClick={() => setRows(rows.slice(1))}>Hoàn tác</button>
        <button onClick={() => { if (confirm('Xóa dữ liệu nhập tay để bắt đầu buổi mới?')) setRows([]) }}>Buổi mới</button>
      </div>
      <div className="max-h-64 overflow-auto">{rows.map(r => <p key={r.msg_id} className="break-words">{new Date(r.timestamp).toLocaleTimeString('vi-VN')} · {r.text_original ?? (r.gift_num ? r.gift_name + ' × ' + r.gift_num : r.views !== undefined ? r.views + ' lượt xem' : r.ccv + ' người đang xem')}</p>)}</div>
    </>}
  </details>
}
