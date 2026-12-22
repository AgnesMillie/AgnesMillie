// node --test ".github/scripts/**/*.test.mjs"
import assert from 'node:assert/strict';
import test from 'node:test';
import { currentYear, fullYear, languageShares, longestStreak, summarize, weeklyTotals } from './metrics.mjs';

const profile = (days, extra = {}) => ({
  contributionsCollection: {
    totalCommitContributions: 0,
    totalPullRequestContributions: 0,
    totalIssueContributions: 0,
    totalPullRequestReviewContributions: 0,
    totalRepositoryContributions: 0,
    restrictedContributionsCount: 0,
    contributionCalendar: {
      totalContributions: days.reduce((sum, [, count]) => sum + count, 0),
      weeks: [{ contributionDays: days.map(([date, contributionCount]) => ({ date, contributionCount })) }],
    },
    ...extra,
  },
  repositories: { nodes: [] },
});

test('o intervalo começa em 1º de janeiro do ano vigente', () => {
  assert.deepEqual(currentYear(new Date('2026-12-22T12:00:00Z')), {
    year: 2026,
    today: '2026-12-22',
    from: '2026-01-01T00:00:00Z',
    to: '2026-12-22T12:00:00.000Z',
  });
});

test('o ano vira sem alteração manual', () => {
  assert.equal(currentYear(new Date('2027-01-01T12:00:00Z')).from, '2027-01-01T00:00:00Z');
});

test('na noite de 31/12 o intervalo não passa de um ano', () => {
  const period = currentYear(new Date('2027-01-01T01:30:00Z')); // 22h30 em São Paulo
  assert.equal(period.year, 2026);
  assert.equal(period.to, '2026-12-31T23:59:59.000Z');
});

test('cobre anos bissextos e deixa os dias futuros em aberto', () => {
  const days = fullYear(2028, '2028-02-29', new Map([['2028-02-29', 3]]));
  assert.equal(days.length, 366);
  assert.deepEqual(days[59], { date: '2028-02-29', count: 3 });
  assert.equal(days[60].count, null);
});

test('maior sequência ignora dias zerados', () => {
  assert.equal(longestStreak([1, 2, 0, 1, 1, 1, 0].map((count) => ({ count }))), 3);
  assert.equal(longestStreak([]), 0);
});

test('dias de outro ano não entram no resumo', () => {
  const data = summarize(profile([['2025-12-31', 50], ['2026-01-01', 2]]), { year: 2026, today: '2026-01-07' }, 'x');
  assert.deepEqual(data.best, { date: '2026-01-01', count: 2 });
  assert.equal(data.activeDays, 1);
  assert.equal(data.weeks[0], 2);
  assert.equal(data.weeks[1], null);
});

test('semanas somam todos os dias e separam zero de futuro', () => {
  const days = fullYear(2026, '2026-01-15', new Map([['2026-01-01', 1], ['2026-01-07', 2], ['2026-01-15', 4]]));
  const weeks = weeklyTotals(days);
  assert.equal(weeks.length, 53);
  assert.deepEqual(weeks.slice(0, 4), [3, 0, 4, null]);
});

test('primeiro dia do ano, ainda sem atividade', () => {
  const data = summarize(profile([['2027-01-01', 0]]), { year: 2027, today: '2027-01-01' }, 'x');
  assert.equal(data.total, 0);
  assert.equal(data.weekly, 0);
  assert.equal(data.best.count, 0);
  assert.deepEqual(data.breakdown, []);
});

test('linguagens somam entre repositórios e ignoram o do próprio perfil', () => {
  const repository = (name, ...languages) => ({
    name,
    languages: { edges: languages.map(([node, size]) => ({ size, node: { name: node } })) },
  });
  const shares = languageShares(
    [repository('a', ['TypeScript', 60], ['CSS', 20]), repository('b', ['TypeScript', 20]), repository('Perfil', ['Python', 900])],
    'perfil',
  );
  assert.deepEqual(shares, [{ name: 'TypeScript', share: 0.8 }, { name: 'CSS', share: 0.2 }]);
});
