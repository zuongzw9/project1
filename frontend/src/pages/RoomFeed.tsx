import { useEffect, useState } from 'react'

const names = {chat:'Tin nhắn',reply:'Phản hồi',gift:'Quà',ccv:'Đang xem',views:'Lượt xem',live_notice:'Thông báo live'}
type Item = {kind:keyof typeof names; event:string; timestamp:number; count:number|null; text:string}
type Report = {messages:number; gifts:number|null; views:number|null; peak_ccv:number|null; recent:Item[]}
type Session = {room:string; live:string; key:string}
const field = 'bg-gray-950 rounded-lg p-3 min-w-0'

export default function RoomFeed() {
  const [session,setSession] = useState<Session>()
  const [report,setReport] = useState<Report>()
  const [error,setError] = useState('')
  useEffect(() => {
    if (!session) return
    const controller = new AbortController()
    const {room,live,key} = session
    let timer:number
    async function refresh() {
      try {
        const response = await fetch('/api/v1/events?' + new URLSearchParams({room, live}), {
          headers:{Authorization:'Bearer ' + key}, cache:'no-store', signal:controller.signal, redirect:'error'
        })
        if (!response.ok) {
          if (controller.signal.aborted) return
          setReport(undefined)
          setError(response.status === 503 ? 'Kho riêng chưa bật hoặc cơ sở dữ liệu chưa sẵn sàng.'
            : response.status === 401 ? 'Khóa 48Portal không đúng.' : 'Không đọc được dữ liệu. Kiểm tra mã phòng và mã buổi.')
          return
        }
        const body:Report = await response.json()
        if (!controller.signal.aborted) { setReport(body); setError('') }
      } catch {
        if (!controller.signal.aborted) { setReport(undefined); setError('Mất kết nối với máy chủ.') }
      }
      if (!controller.signal.aborted) timer = window.setTimeout(refresh,15000)
    }
    refresh()
    return () => { controller.abort(); clearTimeout(timer) }
  },[session])
  return <section className="bg-gray-900 rounded-2xl p-5 space-y-4 border border-gray-700">
    <h2 className="font-bold text-xl">Theo dõi phòng · 48Portal</h2>
    {!session ? <form className="space-y-3" autoComplete="off" onSubmit={e => {
      e.preventDefault()
      const form = new FormData(e.currentTarget)
      setSession({room:String(form.get('room')).trim(),live:String(form.get('live')).trim(),key:String(form.get('key')).trim()})
    }}>
      <p className="text-sm text-gray-300">Dành cho chủ máy chủ đã kết nối nguồn dữ liệu. Chỉ dùng khóa riêng 48Portal. Không nhập mật khẩu Pocket48.</p>
      <div className="grid gap-2 sm:grid-cols-2">
        <input className={field} required name="room" placeholder="Mã phòng" aria-label="Mã phòng"/>
        <input className={field} required name="live" placeholder="Mã buổi phát" aria-label="Mã buổi phát"/>
        <input className={field} required name="key" type="password" autoComplete="off" minLength={32} placeholder="Khóa 48Portal" aria-label="Khóa 48Portal"/>
        <button className="bg-pink-700 rounded-lg p-3">Mở dữ liệu phòng</button>
      </div>
    </form> : <>
      <div className="flex gap-3 justify-between break-all">
        <p>Phòng {session.room} · Buổi {session.live}</p>
        <button className="text-pink-300" onClick={() => {setSession(undefined);setReport(undefined);setError('')}}>Đóng phòng</button>
      </div>
      {error ? <p role="alert" className="text-amber-300">{error}</p> : !report ? <p>Đang tải…</p> : <>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
          {[['Tin nhắn',report.messages],['Số quà',report.gifts],['Đỉnh đồng thời',report.peak_ccv],['Tổng lượt xem',report.views]].map(([label,value]) =>
            <div key={label} className="bg-gray-950 rounded-xl p-3 text-gray-300">{label}<strong className="block text-2xl text-white">{value ?? '—'}</strong></div>)}
        </div>
        <p className="text-xs text-gray-400">50 sự kiện gần nhất · Kiểm tra mỗi 15 giây · Dấu — nghĩa là chưa có số liệu.</p>
        {!report.recent.length && <p>Chưa nhận được sự kiện cho phòng và buổi này.</p>}
        <div className="max-h-80 overflow-auto divide-y divide-gray-700">
          {report.recent.map(item => <div key={item.kind+':'+item.event} className="py-2 break-words">
            <small className="text-pink-300">{new Date(item.timestamp).toLocaleString('vi-VN')} · {names[item.kind]}</small>
            <p>{item.text}{item.kind==='gift' && ' × '}{item.count}</p>
          </div>)}
        </div>
      </>}
    </>}
  </section>
}
