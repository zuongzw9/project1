import RoomFeed from './RoomFeed'
import Yaya from './Yaya'
import ManualLog from './ManualLog'
import RoomReport from './RoomReport'
import { useEffect, useState } from 'react'
import { Radio, Clock, Search, Inbox, Activity, PenLine } from 'lucide-react'

type Live = { id: string; name: string; title: string; last?: number }
type Snapshot = { blocked?: boolean; updated?: number; attempt?: number; error?: string; items?: Live[]; history: Live[] }
const date = (t?: number) => t ? new Date(t * 1000).toLocaleString('vi-VN') : 'Chưa có'

export default function Monitor() {
  const [tab,setTab] = useState(0)
  const [data, setData] = useState<Snapshot>()
  const [failed, setFailed] = useState(false)
  const [query, setQuery] = useState('')
  const [history, setHistory] = useState(false)
  useEffect(() => {
    const controller = new AbortController()
    let timer: number
    async function load() {
      try {
        const response = await fetch('/api/v1/live', { signal: controller.signal, cache: 'no-store' })
        if (!response.ok) throw Error()
        setData(await response.json())
        setFailed(false)
      } catch {
        if (!controller.signal.aborted) setFailed(true)
      } finally {
        if (!controller.signal.aborted) timer = window.setTimeout(load, 15000)
      }
    }
    load()
    return () => { controller.abort(); clearTimeout(timer) }
  }, [])
  const error = failed ? 'Không kết nối được máy chủ' : data?.error
  const rows = (history ? data?.history : data?.items) ?? []
  const visible = rows.filter(item => (item.name + ' ' + item.title).toLowerCase().includes(query.trim().toLowerCase()))
  return <main className="min-h-screen bg-gray-950 text-gray-100">
    <div className="max-w-5xl mx-auto px-5 py-10 space-y-7">
      <header className="flex justify-between items-center">
        <strong className="text-pink-400 tracking-widest">48PORTAL</strong>
        <a href="?demo=1" className="text-sm text-gray-400 underline">Xem giao diện mẫu</a>
      </header>
      <section className="relative overflow-hidden rounded-3xl border border-indigo-900 bg-gradient-to-br from-indigo-950 via-gray-900 to-purple-950 p-6 sm:p-9">
        <Radio aria-hidden="true" className="absolute -right-8 -top-12 w-72 h-72 text-indigo-400 opacity-10"/>
        <div className="relative space-y-3">
          <p className="text-pink-300 text-xs uppercase tracking-widest font-semibold">Pocket48 · Bảng điều khiển</p>
          <h1 className="text-3xl sm:text-4xl font-bold">Theo dõi hoạt động phòng</h1>
          <button onClick={() => setTab(1)} className="flex items-center text-left gap-2 text-sm text-gray-200">
            <span className={'h-2 w-2 rounded-full ' + (error ? 'bg-amber-300' : data?.updated ? 'bg-emerald-400' : 'bg-gray-500')}/>
            {error ? 'Nguồn live gián đoạn · Xem chi tiết →' : data?.updated ? (data.items?.length ?? 0) + ' buổi đang phát →' : 'Đang kiểm tra nguồn live…'}
          </button>
        </div>
      </section>
      <nav aria-label="Chức năng" className="grid grid-cols-2 sm:grid-cols-4 gap-2">
        {[Inbox,Radio,Activity,PenLine].map((Icon,i) =>
          <button key={i} aria-pressed={tab===i} onClick={()=>setTab(i)}
            className={'flex items-center justify-center gap-2 rounded-xl py-3 font-semibold text-sm '+(tab===i?'bg-pink-700 text-white':'bg-gray-900 text-gray-300 hover:bg-gray-800')}>
            <Icon size={17}/>{['Kho tin nhắn','Livestream','Phòng riêng','Ghi chép'][i]}
          </button>)}
      </nav>
      <div hidden={tab!==0}><Yaya /></div>
      <div hidden={tab!==2}><RoomFeed /></div>
      <div hidden={tab!==3}><div className="space-y-4"><ManualLog /><RoomReport /></div></div>
      <div hidden={tab!==1}><div className="space-y-5">
      <section className="rounded-3xl bg-gradient-to-br from-indigo-950 via-gray-900 to-gray-900 border border-gray-800 p-7 space-y-4">
        <div className="flex items-center gap-3 text-pink-300"><Radio/> Pocket48 · Livestream công khai</div>
        <h2 className="text-3xl font-bold" aria-live="polite">{error ? 'Chưa xác nhận được trạng thái live' : data?.updated ? (data.items?.length ?? 0) + ' buổi đang phát' : 'Đang kết nối…'}</h2>
        {error && <p className="text-amber-300">{error}{!data?.blocked && '. Hệ thống sẽ tự thử lại.'}</p>}
        <p className="text-gray-400 text-sm flex flex-wrap gap-2"><Clock size={18}/> Cập nhật thành công · {date(data?.updated)} {error && ' · Lần kiểm tra gần nhất: ' + date(data?.attempt)}</p>
      </section>
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="flex gap-4">{[error ? 'Dữ liệu gần nhất' : 'Đang phát', 'Lịch sử'].map((label,i) =>
          <button key={i} onClick={() => setHistory(Boolean(i))} aria-pressed={history === Boolean(i)}
            className={history === Boolean(i) ? 'text-pink-400 font-bold' : 'text-gray-400'}>{label}</button>)}</div>
        <label className="flex items-center gap-2 bg-gray-900 p-3 rounded-xl"><Search size={16}/>
          <input className="bg-transparent" aria-label="Tìm livestream" placeholder="Tìm tên hoặc tiêu đề" value={query} onChange={e => setQuery(e.target.value)}/>
        </label>
      </div>
      {!visible.length && <p className="py-12 text-center text-gray-400">{rows.length ? 'Không có kết quả phù hợp.' : history ? 'Chưa ghi nhận buổi phát nào.' : error || !data?.updated ? 'Chưa có dữ liệu để hiển thị.' : 'Hiện chưa có buổi phát công khai.'}</p>}
      <div className="grid gap-4 sm:grid-cols-2">{visible.map(item =>
        <article key={item.id} className="p-5 bg-gray-900 rounded-xl border border-gray-800 break-words">
          <h2 className="text-xl font-semibold">{item.name}</h2>
          <p className="text-gray-300 my-2">{item.title}</p>
          <small className="text-pink-300">{history ? 'Ghi nhận lần cuối · ' + date(item.last) : error ? 'Dữ liệu cũ' : 'Đang phát'}</small>
        </article>)}</div>
      </div></div>
    </div>
  </main>
}
