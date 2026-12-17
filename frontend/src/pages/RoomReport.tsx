import { useState } from 'react'

type Entry = { timestamp: number; text_original?: string; gift_num?: number; gift_name?: string; ccv?: number; views?: number }
type Report = { room: string; live: string; messages: Entry[]; gifts: Entry[]; viewers: Entry[]; views: Entry[] }

function parseReport(raw: string): Report {
  const data = JSON.parse(raw)
  const room = data.room_id
  const live = data.live_id
  if (typeof room !== 'string' || !room.trim() || typeof live !== 'string' || !live.trim()) throw Error()
  const seen = new Set<string>()
  function rows(key: string): Entry[] {
    const list = data[key] ?? []
    if (!Array.isArray(list)) throw Error()
    return list.filter(row => {
      if (!Number.isSafeInteger(row.timestamp) || row.timestamp < 1e12 || row.timestamp > 1e13) throw Error()
      if (key === 'view_metrics') {
        if (row.live_id !== live || !Number.isSafeInteger(row.views) || row.views < 0) throw Error()
      } else if (key === 'ccv_metrics') {
        if (row.live_id !== live || !Number.isSafeInteger(row.ccv) || row.ccv < 0) throw Error()
      } else {
        if (row.room_id !== room || !row.msg_id) throw Error()
        if (key === 'chat_logs' && typeof row.text_original !== 'string') throw Error()
        if (key === 'gift_logs' && (typeof row.gift_name !== 'string' || !Number.isSafeInteger(row.gift_num) || row.gift_num < 1)) throw Error()
      }
      const id = key + ':' + (key.endsWith('_metrics') ? row.timestamp : row.msg_id)
      if (seen.has(id)) return false
      seen.add(id)
      return true
    }).sort((a, b) => b.timestamp - a.timestamp)
  }
  const report = { room, live, messages: rows('chat_logs'), gifts: rows('gift_logs'), viewers: rows('ccv_metrics'), views: rows('view_metrics') }
  if (!report.messages.length && !report.gifts.length && !report.viewers.length && !report.views.length) throw Error()
  return report
}

export default function RoomReport() {
  const [report, setReport] = useState<Report>()
  const [error, setError] = useState('')
  async function open(file: File) {
    setReport(undefined)
    setError('')
    try {
      if (file.size > 5 * 1024 * 1024) throw Error()
      setReport(parseReport(await file.text()))
    } catch {
      setError('Không đọc được tệp. Kiểm tra kích thước, mã phòng, mã live và định dạng dữ liệu.')
    }
  }
  return <details className="rounded-xl border border-gray-800 p-5 space-y-4">
    <summary className="cursor-pointer font-semibold">Tin nhắn, quà tặng và người xem · Tệp cục bộ</summary>
    <p className="text-sm text-gray-400">Chọn tệp JSON của dự án mà bạn được phép sử dụng (tối đa 5 MB). Tệp chỉ được đọc trong trình duyệt. Dữ liệu này không cập nhật trực tiếp.</p>
    <input type="file" accept=".json" className="max-w-full" onChange={e => {
      const file = e.target.files?.[0]
      e.target.value = ''
      if (file) void open(file)
    }}/>
    {error && <p role="alert" className="text-amber-300">{error}</p>}
    {report && <>
      <div className="flex flex-wrap justify-between gap-3">
        <strong>Phòng {report.room} · Live {report.live}</strong>
        <button className="text-pink-300" onClick={() => setReport(undefined)}>Đóng dữ liệu</button>
      </div>
      <div className="grid sm:grid-cols-3 gap-4">
        <p>Tin nhắn · {report.messages.length || 'Chưa có dữ liệu'}</p>
        <p>Quà · {report.gifts.reduce((n, g) => n + (g.gift_num ?? 0), 0) || 'Chưa có dữ liệu'}</p>
        <p>Người xem đồng thời cao nhất · {report.viewers.length ? report.viewers.reduce((n, v) => Math.max(n, v.ccv ?? 0), 0) : 'Chưa có dữ liệu'}</p>
      </div>
      <div className="max-h-80 overflow-auto space-y-2 text-sm">
        {[...report.messages, ...report.gifts, ...report.viewers, ...report.views].sort((a,b) => b.timestamp - a.timestamp).slice(0,200).map((row,i) =>
          <p key={i} className="break-words"><time className="text-gray-400">{new Date(row.timestamp).toLocaleString('vi-VN')} · </time>
            {row.text_original ?? (row.views !== undefined ? row.views + ' lượt xem' : row.ccv !== undefined ? row.ccv + ' người đang xem' : row.gift_name + ' × ' + row.gift_num)}</p>)}
      </div>
    </>}
  </details>
}
