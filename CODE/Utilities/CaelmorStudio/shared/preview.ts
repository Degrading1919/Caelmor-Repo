import { object, records, string, words } from './quest.js';
import type { Data } from './types.js';

export type PreviewModel = {
  quest: Data; actions: Data[]; targets: Data[]; items: Data[]; exclusive: Data[];
  enemyLoot: string[]; flockTargets: string[]; placed?: string[];
};
export type PreviewState = { stage: number; flags: string[]; items: Record<string, number>; counters: Record<string, number>; carry: string };
export type Choice = { action: Data; offered: string[]; blocked: string[] };

function misses(condition: Data, flags: string[]) {
  const required = words(condition.all).filter(flag => !flags.includes(flag)).map(f => 'Requires ' + f);
  const forbidden = words(condition.none).filter(flag => flags.includes(flag)).map(f => 'Blocked by ' + f);
  const options = words(condition.any);
  const count = Number(condition.anyCount || 0);
  return [...required, ...forbidden, ...(options.filter(f => flags.includes(f)).length < count ? ['Needs ' + count + ' of ' + options.join(', ')] : [])];
}
export function initialPreview(model: PreviewModel, stage: number): PreviewState {
  const before = records(model.quest.stages).slice(0, stage);
  const counters: Record<string, number> = {};
  before.flatMap(s => records(s.counterRequirements)).forEach(r => {
    const id = string(r.id);
    counters[id] = Math.max(counters[id] || 0, Number(r.min));
  });
  return { stage, flags: [...new Set([...words(model.quest.all), ...before.flatMap(s => words(s.all))])], items: {}, counters, carry: '' };
}
function inputs(model: PreviewModel, state: PreviewState, action: Data) {
  const total: Record<string, number> = {};
  const add = (id: string, amount: number) => { total[id] = (total[id] || 0) + amount; };
  for (const item of records(action.inputs)) add(string(item.id), Number(item.count));
  for (const requirement of records(action.tagInputs)) {
    let left = Number(requirement.count);
    const candidates = model.items.filter(item => words(item.tags).includes(string(requirement.tag))).map(item => string(item.id)).sort();
    for (const id of candidates) {
      const amount = Math.max(0, Math.min(left, (state.items[id] || 0) - (total[id] || 0)));
      if (amount) add(id, amount);
      left -= amount;
    }
    if (left) return { total, issue: 'Needs items tagged ' + string(requirement.tag) };
  }
  return { total, issue: '' };
}
export function previewChoices(model: PreviewModel, state: PreviewState, targetId: string): Choice[] {
  const target = model.targets.find(t => t.id === targetId);
  if (!target || target.kind !== 'npc') return [];
  return model.actions.filter(a => a.target === targetId && (a.kind === 'dialogue' || a.kind === 'inspect')).map(action => {
    const stageMax = Number(action.maxStage ?? -1);
    const once = string(action.once);
    const offered = [...misses(action, state.flags), ...misses(target, state.flags)];
    if (model.placed && !model.placed.includes(targetId)) offered.push('Target is absent from the current placement snapshot');
    if (once && state.flags.includes(once)) offered.push('Already used once');
    if (model.exclusive.some(g => words(g.flags).some(f => words(action.flags).includes(f)) && words(g.flags).some(f => state.flags.includes(f)))) {
      offered.push('Exclusive response was already chosen');
    }
    if (action.quest === model.quest.id) {
      offered.push(...misses({ all: model.quest.all }, state.flags));
      if (state.stage < Number(action.minStage || 0) || stageMax >= 0 && state.stage > stageMax) offered.push('Outside its supported stage window');
    }
    const carry = string(action.requiresCarry);
    if (carry && (carry === '-' ? !!state.carry : carry !== state.carry)) offered.push('Carry requirement: ' + carry);
    const needed = inputs(model, state, action);
    if (needed.issue) offered.push(needed.issue);
    const blocked = Object.entries(needed.total).filter(([id, n]) => (state.items[id] || 0) < n).map(([id, n]) => 'Needs ' + n + ' × ' + id);
    if (words(action.removeItems).some(id => needed.total[id] > 0)) blocked.push('This exchange consumes and clears the same inventory entry.');
    if (action.tool && !(state.items[string(action.tool)] > 0)) blocked.push('Needs tool ' + string(action.tool));
    if (action.flock || model.flockTargets.includes(targetId) || model.enemyLoot.includes(string(action.id)) || Number(action.cooldown) > 0 || Number(action.ticks) > 0) {
      blocked.push('This exchange depends on timing, an encounter, or world opportunity state');
    }
    return { action, offered, blocked };
  });
}
export function applyChoice(model: PreviewModel, state: PreviewState, target: string, id: string): PreviewState {
  const choice = previewChoices(model, state, target).find(c => c.action.id === id);
  if (!choice || choice.offered.length || choice.blocked.length) throw new Error('This option cannot be applied in the current preview.');
  const action = choice.action;
  const next = structuredClone(state);
  for (const [item, amount] of Object.entries(inputs(model, state, action).total)) next.items[item] = (next.items[item] || 0) - amount;
  for (const item of words(action.removeItems)) next.items[item] = 0;
  const conditional = records(action.conditionalOutputs).filter(output => misses(output, state.flags).length === 0);
  for (const item of [...records(action.outputs), ...conditional]) {
    const id = string(item.id);
    next.items[id] = (next.items[id] || 0) + Number(item.count);
  }
  for (const effect of records(action.counterEffects)) {
    const id = string(effect.id);
    next.counters[id] = (next.counters[id] || 0) + Number(effect.amount);
  }
  next.flags = [...new Set([...state.flags, ...words(action.flags), string(action.once)].filter(Boolean))];
  if (action.carry) next.carry = action.carry === '-' ? '' : string(action.carry);
  const stages = records(model.quest.stages);
  while (next.stage < stages.length && !misses({ all: model.quest.all }, next.flags).length && !misses(stages[next.stage], next.flags).length &&
    records(stages[next.stage].counterRequirements).every(r => (next.counters[string(r.id)] || 0) >= Number(r.min))) next.stage++;
  return next;
}

export function previewConditions(model: PreviewModel) {
  const source = [model.quest, ...records(model.quest.stages), ...model.actions, ...model.targets, ...model.exclusive,
    ...model.actions.flatMap(action => records(action.conditionalOutputs))];
  return [...new Set(source.flatMap(f => [...words(f.all), ...words(f.none), ...words(f.any), ...words(f.flags), string(f.once)].filter(Boolean)))].sort();
}
