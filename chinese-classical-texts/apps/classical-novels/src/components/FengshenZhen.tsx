import { useState } from 'react';
import { characterHref } from '../lib/sna';
import { type ZhenArray, type ZhenIndex, type ZhenRow } from '../lib/fengshenZhen';

interface Props {
  index: ZhenIndex;
}

const CHAR_PAGES = new Set(['闻仲', '姜子牙', '哪吒', '太乙真人', '元始天尊', '通天教主', '申公豹']);

const TOPIC: Record<string, string> = {
  shijue: '十绝阵',
  zhuxian: '诛仙阵',
  wanxian: '万仙阵',
};

function charLink(name: string) {
  if (!CHAR_PAGES.has(name)) return name;
  return (
    <a className="hover:underline" style={{ color: 'var(--accent)' }} href={characterHref('fengshen', name)}>
      {name}
    </a>
  );
}

function ArrayTable({ rows }: { rows: ZhenRow[] }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm" style={{ borderCollapse: 'collapse' }}>
        <thead>
          <tr className="text-left text-muted">
            <th className="py-2 pr-3">#</th>
            <th className="py-2 pr-3">阵</th>
            <th className="py-2 pr-3">阵主</th>
            <th className="py-2 pr-3">破阵</th>
            <th className="py-2 pr-3">先入阵亡</th>
            <th className="py-2 pr-3">法宝</th>
            <th className="py-2">回</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id} style={{ borderTop: '1px solid var(--line)' }}>
              <td className="py-1.5 pr-3 text-muted">{r.seq}</td>
              <td className="py-1.5 pr-3">
                {r.name}
                {r.name_raw && r.name_raw !== r.name && (
                  <span className="ml-1 text-xs text-muted">底本{r.name_raw}</span>
                )}
              </td>
              <td className="py-1.5 pr-3">
                {charLink(r.lord)}
                <span className="ml-1 text-muted">{r.lord_title}</span>
              </td>
              <td className="py-1.5 pr-3">{charLink(r.breaker)}</td>
              <td className="py-1.5 pr-3 text-muted">{r.fallen.length ? r.fallen.join('、') : '—'}</td>
              <td className="py-1.5 pr-3">
                {r.treasures.length ? (
                  r.treasures.map((id) => (
                    <a
                      key={id}
                      className="chip chip-md mr-1 hover:underline"
                      style={{ color: 'var(--accent)' }}
                      href={`/fengshen/i/${encodeURIComponent(id)}`}
                    >
                      {id}
                    </a>
                  ))
                ) : (
                  <span className="text-muted">阵中物未另建页</span>
                )}
              </td>
              <td className="py-1.5 whitespace-nowrap">
                <a className="hover:underline" style={{ color: 'var(--primary)' }} href={`/fengshen/read/${r.chapter_set}`}>
                  {r.chapter_set}
                </a>
                {r.chapter_break !== r.chapter_set && (
                  <>
                    –
                    <a className="hover:underline" style={{ color: 'var(--primary)' }} href={`/fengshen/read/${r.chapter_break}`}>
                      {r.chapter_break}
                    </a>
                  </>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function ArrayPanel({ arr }: { arr: ZhenArray }) {
  const topic = TOPIC[arr.id];
  return (
    <div className="space-y-4">
      <p className="text-sm text-muted">
        {arr.note ??
          (arr.id === 'shijue'
            ? '十天君十阵。破阵从第45回到第51回。截教仙不是西游妖怪，也不画朝歌军阵图。'
            : arr.id === 'zhuxian'
              ? '第73回授四剑，第78回三教会破。戮仙第77/84回底本作戳仙。不一次建多宝人物页。'
              : '第82回大会，第83回三大士收狮象犼，第84回破阵。底本只写六魂，不写幡。')}
      </p>
      {arr.status === 'seeded' && arr.rows?.length ? (
        <ArrayTable rows={arr.rows} />
      ) : (
        <p className="text-sm text-muted">{arr.note ?? '细谱未抽。'}</p>
      )}
      {arr.rows?.find((r) => r.note) && (
        <p className="text-xs text-muted">{arr.rows.find((r) => r.id === '烈阵' || r.id === '戮仙门' || r.id === '万仙总阵')?.note}</p>
      )}
      <p className="text-sm">
        {topic && (
          <a className="hover:underline" style={{ color: 'var(--accent)' }} href={`/fengshen/topics/${encodeURIComponent(topic)}`}>
            {topic}专题
          </a>
        )}
        {arr.event && (
          <a className="ml-3 hover:underline" style={{ color: 'var(--accent)' }} href={`/fengshen/e/${arr.event}`}>
            大事记
          </a>
        )}
        {arr.chapters.map((n) => (
          <a key={n} className="ml-2 hover:underline" style={{ color: 'var(--primary)' }} href={`/fengshen/read/${n}`}>
            第{n}回
          </a>
        ))}
      </p>
    </div>
  );
}

export default function FengshenZhen({ index }: Props) {
  const seeded = index.arrays.filter((a) => a.status === 'seeded');
  const stubs = index.arrays.filter((a) => a.status === 'stub');
  const [active, setActive] = useState(seeded[0]?.id ?? index.arrays[0]?.id ?? 'shijue');
  const current = index.arrays.find((a) => a.id === active) ?? seeded[0];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap gap-2">
        {seeded.map((a) => (
          <button
            key={a.id}
            type="button"
            className="chip"
            style={{
              color: a.id === active ? 'var(--primary)' : 'var(--muted)',
              borderColor: a.id === active ? 'var(--primary)' : undefined,
            }}
            onClick={() => setActive(a.id)}
          >
            {a.label}
            <span className="ml-1 text-xs">{a.rows?.length ?? 0}</span>
          </button>
        ))}
      </div>

      {current ? <ArrayPanel arr={current} /> : <p className="text-sm text-muted">无阵谱数据。</p>}

      {stubs.map((a) => (
        <p key={a.id} className="text-sm">
          <span className="chip mr-2">{a.label}</span>
          <span className="text-muted">{a.note}</span>
          {a.chapters.map((n) => (
            <a key={n} className="ml-2 hover:underline" style={{ color: 'var(--accent)' }} href={`/fengshen/read/${n}`}>
              第{n}回
            </a>
          ))}
        </p>
      ))}

      <p className="text-sm">
        已有人物页：
        {['通天教主', '元始天尊', '姜子牙', '闻仲', '哪吒', '申公豹'].map((id) => (
          <a key={id} className="ml-2 hover:underline" style={{ color: 'var(--accent)' }} href={characterHref('fengshen', id)}>
            {id}
          </a>
        ))}
      </p>
    </div>
  );
}
