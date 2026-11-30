import { useEffect } from 'react';
import { engine } from '../../audio/engine';
import type { LayerConfig } from '../../audio/sequence';
import type { Instrument, Performance } from '../../data/types';
import { IconSound } from '../common/Icons';

interface Props {
  instruments: Instrument[];
  layers: LayerConfig[];
  onChange: (layers: LayerConfig[]) => void;
  performances?: Performance[];
  activePerformanceId?: string | null;
  onPerformance?: (p: Performance) => void;
  /** 试音的参考音高（曲谱主音） */
  tonicMidi?: number;
  /** 这首曲谱里实际出现的音，用来关掉盖不住全曲的音区 */
  noteMidis?: number[];
}

const OCTAVES = [
  { v: -12, label: '低八度' },
  { v: 0, label: '原位' },
  { v: 12, label: '高八度' },
];

function covers(inst: Instrument, shift: number, notes: number[]) {
  if (inst.unpitched) return shift === 0;
  return notes.every((n) => n + shift >= inst.sampleLow && n + shift <= inst.sampleHigh);
}

export function InstrumentRack({ instruments, layers, onChange, performances, activePerformanceId, onPerformance, tonicMidi = 62, noteMidis = [] }: Props) {
  useEffect(() => {
    if (!noteMidis.length) return;
    const playable = (inst: Instrument) => OCTAVES.some((o) => covers(inst, o.v, noteMidis));
    let next = layers.map((layer) => {
      const inst = instruments.find((i) => i.id === layer.instrumentId);
      if (!inst) return layer;
      if (!playable(inst)) return layer.enabled ? { ...layer, enabled: false } : layer;
      if (covers(inst, layer.octaveShift, noteMidis)) return layer;
      const fallback = OCTAVES.find((o) => covers(inst, o.v, noteMidis))!.v;
      return { ...layer, octaveShift: fallback };
    });
    if (!next.some((l) => l.enabled)) {
      const idx = next.findIndex((layer) => {
        const inst = instruments.find((i) => i.id === layer.instrumentId);
        return Boolean(inst && playable(inst));
      });
      if (idx >= 0) {
        const inst = instruments.find((i) => i.id === next[idx].instrumentId)!;
        const fallback = OCTAVES.find((o) => covers(inst, o.v, noteMidis))!.v;
        next = next.map((l, i) => (i === idx ? { ...l, enabled: true, octaveShift: fallback } : l));
      }
    }
    if (next.some((layer, i) => layer.enabled !== layers[i].enabled || layer.octaveShift !== layers[i].octaveShift)) onChange(next);
  }, [instruments, layers, noteMidis, onChange]);

  const enabledCount = layers.filter((l) => l.enabled).length;
  const update = (id: string, patch: Partial<LayerConfig>) =>
    onChange(layers.map((l) => (l.instrumentId === id ? { ...l, ...patch } : l)));

  return (
    <div className="rack">
      {performances && performances.length > 0 && (
        <div className="rack-perfs">
          <span className="rack-label">演奏版本</span>
          {performances.map((p) => (
            <button
              key={p.id}
              type="button"
              className={`chip${activePerformanceId === p.id ? ' is-on' : ''}`}
              onClick={() => onPerformance?.(p)}
              title={p.source.note}
            >
              {p.title}
            </button>
          ))}
          <span className={`chip chip-static${activePerformanceId ? '' : ' is-on'}`}>自定义组合</span>
        </div>
      )}
      <div className="rack-grid">
        {instruments.map((inst) => {
          const layer = layers.find((l) => l.instrumentId === inst.id);
          if (!layer) return null;
          const preset = inst.presets.find((p) => p.id === layer.presetId) ?? inst.presets[0];
          const octaves = OCTAVES.filter((o) => (inst.unpitched ? o.v === 0 : !noteMidis.length || covers(inst, o.v, noteMidis)));
          const canPlay = octaves.length > 0;
          const lastOne = layer.enabled && enabledCount === 1;
          return (
            <section key={inst.id} className={`rack-card${layer.enabled ? ' is-on' : ''}${canPlay ? '' : ' is-gap'}`}>
              <header>
                <label className="rack-toggle" title={canPlay ? (lastOne ? '至少保留一件乐器' : undefined) : '这段录音盖不住这首曲子的每一个音'}>
                  <input
                    type="checkbox"
                    checked={layer.enabled && canPlay}
                    disabled={lastOne || !canPlay}
                    onChange={(e) => update(inst.id, { enabled: e.target.checked })}
                  />
                  <span className="rack-name">{inst.name}</span>
                  <small>{inst.family}</small>
                </label>
                <button
                  type="button"
                  className="icon-btn"
                  onClick={() => void engine.previewNote(preset, inst.id, tonicMidi + layer.octaveShift + 7)}
                  aria-label={`试听${inst.name}·${preset.name}`}
                  title="试音"
                >
                  <IconSound />
                </button>
              </header>
              <div className="rack-presets" role="radiogroup" aria-label={`${inst.name}音色`}>
                {inst.presets.map((p) => (
                  <button
                    key={p.id}
                    type="button"
                    role="radio"
                    aria-checked={p.id === preset.id}
                    className={p.id === preset.id ? 'is-on' : ''}
                    onClick={() => {
                      update(inst.id, { presetId: p.id });
                      void engine.previewNote(p, inst.id, tonicMidi + layer.octaveShift + 7);
                    }}
                    title={p.description}
                  >
                    {p.name}
                  </button>
                ))}
              </div>
              <p className="rack-desc">{preset.description}</p>
              <div className="rack-controls">
                <label>
                  <span>音量</span>
                  <input
                    type="range"
                    min={0}
                    max={1.2}
                    step={0.05}
                    value={layer.gain}
                    onChange={(e) => update(inst.id, { gain: Number(e.target.value) })}
                  />
                </label>
                {canPlay ? (
                  <label>
                    <span>音区</span>
                    <select value={layer.octaveShift} onChange={(e) => update(inst.id, { octaveShift: Number(e.target.value) })}>
                      {octaves.map((o) => (
                        <option key={o.v} value={o.v}>
                          {o.label}
                        </option>
                      ))}
                    </select>
                  </label>
                ) : (
                  <p className="rack-gap">盖不住全曲</p>
                )}
              </div>
            </section>
          );
        })}
      </div>
      <p className="rack-foot">旋律乐器盖不住这首曲子的每个音时不能打开。击节不跟音高走，每次都是同一下原录音。洞箫用的是尺八。出处见「关于」。</p>
    </div>
  );
}
