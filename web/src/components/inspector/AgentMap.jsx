import { duration, tr } from '../../lib/i18n.js';
import { useDentAi } from '../../lib/useDentAi.jsx';
import { agentStatusLabels } from './parts.jsx';

/* Fixed coordinates on a 360 × 206 grid. The Summary Agent has no
   connector because it isn't part of the patient route. */
const PLACE = {
  router: [105, 0, 150, 46], info: [0, 78, 84, 50], booking: [92, 78, 84, 50], triage: [184, 78, 84, 50], chat: [276, 78, 84, 50],
  evaluator: [0, 156, 176, 46], summary: [184, 156, 176, 46],
};
const CENTRE = { info: 41, booking: 133, triage: 225, chat: 317 };
const TRUNK = 179;

const NODE = {
  done: 'border-teal bg-white text-navy', running: 'border-teal bg-white text-navy ring-3 ring-teal-tint', queued: 'border-strong bg-white text-quiet',
  stopped: 'border-amber bg-white text-navy', error: 'border-amber bg-white text-navy',
  unreached: 'border-transparent bg-sand text-quiet hover:border-edge',
  skipped: 'border-transparent bg-sand text-quiet hover:border-edge', idle: 'border-transparent bg-sand text-quiet hover:border-edge',
};
const BADGE = { done: 'bg-teal', running: 'animate-breathe bg-teal', queued: 'bg-[#68717e]', stopped: 'bg-amber', error: 'bg-amber' };

function Line({ on, ...box }) {
  return <div aria-hidden="true" className={`absolute transition-colors duration-200 ${on ? 'z-1 bg-teal' : 'bg-strong'}`} style={box} />;
}

export function AgentMap({ states, selected, onSelect }) {
  const { lang, t } = useDentAi();
  const names = agentStatusLabels(t);
  const reached = (id) => ['done', 'running', 'error', 'stopped'].includes(states.find((s) => s.agent.id === id).status);
  const branch = Object.keys(CENTRE).find(reached);
  const x = branch ? CENTRE[branch] : TRUNK;
  return (
    <div className="-mx-1 overflow-x-auto px-1 pt-2.5 pb-1">
      <div className="relative h-[206px] w-[360px]">
        <Line on={!!branch} left={179} top={46} width={2} height={16} />
        <Line left={41} top={61} width={278} height={2} />
        {branch && <Line on left={Math.min(x, TRUNK)} top={61} width={Math.abs(TRUNK - x) + 2} height={2} />}
        {Object.entries(CENTRE).map(([id, left]) => <Line key={id} on={id === branch} left={left} top={61} width={2} height={17} />)}
        <Line on={reached('evaluator')} left={41} top={128} width={2} height={28} />

        {states.map(({ agent, status, step, index }) => {
          const [left, top, width, height] = PLACE[agent.id];
          const waiting = agent.id === 'summary' && (status === 'skipped' || status === 'idle');
          return (
            <button key={agent.id} type="button" aria-pressed={selected === agent.id} aria-label={`${tr(agent.name, lang)}, ${names[status]}`} onClick={() => onSelect(selected === agent.id ? null : agent.id)}
              style={{ left, top, width, height }}
              className={`absolute z-2 flex flex-col items-center justify-center rounded-[9px] border transition ${NODE[status]} ${selected === agent.id ? 'outline-2 outline-offset-1 outline-navy' : ''}`}>
              {index >= 0 && status !== 'unreached' && <span className={`num absolute -top-2 left-2 h-[17px] min-w-[17px] rounded-full text-center text-[10.5px] leading-[17px] font-medium text-white ${BADGE[status]}`}>{index + 1}</span>}
              <span className={`text-[12.5px] leading-[17px] ${step && status !== 'unreached' ? 'font-semibold' : 'font-medium'}`}>{tr(agent.name, lang)}</span>
              <span className="text-[11px] leading-[15px]">{status === 'done' ? duration(step.ms, lang) : waiting ? t.onRequest : names[status]}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
