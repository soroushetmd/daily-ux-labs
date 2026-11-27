export const fields = [
  { key: 'rent', label: 'Monthly rent', group: 'Cost', kind: 'money', material: true },
  { key: 'mandatoryFees', label: 'Mandatory monthly fees', group: 'Cost', kind: 'money', material: true },
  { key: 'availableDate', label: 'Available date', group: 'Timing', kind: 'text', material: true },
  { key: 'leaseTerm', label: 'Minimum lease term', group: 'Policy', kind: 'text', material: true },
  { key: 'pets', label: 'Pet policy', group: 'Policy', kind: 'text', material: true },
  { key: 'parking', label: 'Parking', group: 'Amenity', kind: 'text', material: false },
  { key: 'laundry', label: 'Laundry', group: 'Amenity', kind: 'text', material: false }
];

export function formatValue(value, kind) {
  if (value === null || value === undefined || value === '') return 'Not stated';
  if (kind === 'money') return new Intl.NumberFormat('en-CA', { style: 'currency', currency: 'CAD', maximumFractionDigits: 0 }).format(value);
  return String(value);
}

export function compareSnapshots(previous, current) {
  if (!previous || !current) throw new TypeError('Two snapshots are required.');
  return fields.flatMap(field => {
    const before = previous[field.key];
    const after = current[field.key];
    if (Object.is(before, after)) return [];
    let direction = 'changed';
    if (field.kind === 'money' && typeof before === 'number' && typeof after === 'number') {
      direction = after > before ? 'increased' : 'decreased';
    } else if ((before === null || before === '') && after) {
      direction = 'added';
    } else if (before && (after === null || after === '')) {
      direction = 'removed';
    }
    return [{ ...field, before, after, direction }];
  });
}

export function monthlyTotal(snapshot) {
  const rent = Number.isFinite(snapshot?.rent) ? snapshot.rent : 0;
  const fees = Number.isFinite(snapshot?.mandatoryFees) ? snapshot.mandatoryFees : 0;
  return rent + fees;
}

export function buildSummary(previous, current, changes) {
  const totalDelta = monthlyTotal(current) - monthlyTotal(previous);
  return {
    changeCount: changes.length,
    materialCount: changes.filter(change => change.material).length,
    totalDelta,
    unchangedCount: fields.length - changes.length
  };
}

export function impactText(change) {
  if (change.kind === 'money') {
    const delta = change.after - change.before;
    return `${delta > 0 ? '+' : '−'}${formatValue(Math.abs(delta), 'money')} per month`;
  }
  if (change.direction === 'removed') return 'Previously stated detail is no longer available.';
  if (change.direction === 'added') return 'A previously unstated detail is now disclosed.';
  return 'Review this updated term before continuing.';
}
