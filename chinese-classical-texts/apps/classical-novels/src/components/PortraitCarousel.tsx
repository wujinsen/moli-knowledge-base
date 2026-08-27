import { useCallback, useEffect, useId, useRef, useState } from 'react';
import type { PortraitSlide } from '../lib/portraits';
import { ordinalLabel, type ReaderUnit } from '../lib/readerUnit';

export interface PortraitCarouselSlide extends PortraitSlide {
  href?: string;
}

interface Props {
  slides: PortraitCarouselSlide[];
  credit?: string;
  unit?: ReaderUnit;
}

export default function PortraitCarousel({ slides, credit, unit = '回' }: Props) {
  const labelId = useId();
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [i, setI] = useState(0);
  const [open, setOpen] = useState(false);
  const n = slides.length;
  const go = useCallback(
    (dir: -1 | 1) => {
      if (n < 2) return;
      setI((cur) => (cur + dir + n) % n);
    },
    [n],
  );

  useEffect(() => {
    const el = dialogRef.current;
    if (!el) return;
    if (open && !el.open) el.showModal();
    if (!open && el.open) el.close();
  }, [open]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'ArrowLeft') go(-1);
      if (e.key === 'ArrowRight') go(1);
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [open, go]);

  const slide = n > 0 ? slides[((i % n) + n) % n] : undefined;
  if (!slide) return null;

  const caption = (headingId?: string) => (
    <>
      <p id={headingId} className="entity-portrait-scene">
        <span className="entity-portrait-kicker">
          {i + 1}/{n}
        </span>
        {slide.href ? (
          <a href={slide.href}>{ordinalLabel(slide.chapter, unit)} · {slide.scene}</a>
        ) : (
          <span>
            {ordinalLabel(slide.chapter, unit)} · {slide.scene}
          </span>
        )}
      </p>
      {slide.costume && <p className="entity-portrait-costume">{slide.costume}</p>}
      {slide.quote && <p className="entity-portrait-quote">「{slide.quote}」</p>}
      {credit && <p className="entity-portrait-credit">{credit}</p>}
    </>
  );

  return (
    <figure className="entity-portrait entity-portrait--carousel">
      <div className="portrait-stage" role="region" aria-roledescription="carousel" aria-labelledby={labelId}>
        <img
          className="portrait-thumb"
          src={slide.src}
          alt={slide.alt}
          role="button"
          tabIndex={0}
          aria-haspopup="dialog"
          aria-label="点击放大查看"
          onClick={() => setOpen(true)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              setOpen(true);
            }
          }}
        />
        {n > 1 && (
          <>
            <button type="button" className="portrait-nav portrait-nav--prev" onClick={() => go(-1)} aria-label="上一幅">
              ‹
            </button>
            <button type="button" className="portrait-nav portrait-nav--next" onClick={() => go(1)} aria-label="下一幅">
              ›
            </button>
          </>
        )}
      </div>
      <figcaption>{caption(labelId)}</figcaption>
      {n > 1 && (
        <div className="portrait-dots" role="tablist" aria-label="画像场景">
          {slides.map((s, idx) => (
            <button
              key={s.id}
              type="button"
              role="tab"
              aria-selected={idx === i}
              className={idx === i ? 'is-active' : undefined}
              onClick={() => setI(idx)}
            >
              {ordinalLabel(s.chapter, unit)}{s.label ? ` · ${s.label}` : ''}
            </button>
          ))}
        </div>
      )}

      <dialog
        ref={dialogRef}
        className="portrait-lightbox"
        aria-label={`${slide.alt}（放大）`}
        onClose={() => setOpen(false)}
        onClick={(e) => {
          if (e.target === dialogRef.current) setOpen(false);
        }}
      >
        <button type="button" className="portrait-lightbox-close" aria-label="关闭" onClick={() => setOpen(false)}>
          ×
        </button>
        {n > 1 && (
          <>
            <button type="button" className="portrait-nav portrait-nav--prev" onClick={() => go(-1)} aria-label="上一幅">
              ‹
            </button>
            <button type="button" className="portrait-nav portrait-nav--next" onClick={() => go(1)} aria-label="下一幅">
              ›
            </button>
          </>
        )}
        <img className="portrait-lightbox-img" src={slide.src} alt={slide.alt} />
        <div className="portrait-lightbox-cap">{caption()}</div>
      </dialog>
    </figure>
  );
}
