// Contas sobre os dados do perfil, sempre recortadas no ano vigente.

const TIME_ZONE = 'America/Sao_Paulo';
const DAY_MS = 86_400_000;

/** Ano vigente e intervalo da consulta. Vira sozinho em 1º de janeiro. */
export function currentYear(now = new Date()) {
  const today = new Intl.DateTimeFormat('en-CA', { timeZone: TIME_ZONE }).format(now); // AAAA-MM-DD
  const year = Number(today.slice(0, 4));
  // A API recusa intervalos acima de um ano, o que ocorreria na noite de 31/12,
  // quando em UTC já é janeiro.
  const end = new Date(Math.min(now.getTime(), Date.parse(`${year}-12-31T23:59:59Z`)));
  return { year, today, from: `${year}-01-01T00:00:00Z`, to: end.toISOString() };
}

/** Todos os dias do ano, com `count: null` nos que ainda não chegaram. */
export function fullYear(year, today, counts) {
  const days = [];
  for (let time = Date.UTC(year, 0, 1); new Date(time).getUTCFullYear() === year; time += DAY_MS) {
    const date = new Date(time).toISOString().slice(0, 10);
    days.push({ date, count: date <= today ? (counts.get(date) ?? 0) : null });
  }
  return days;
}

/** Soma de cada bloco de sete dias desde 1º de janeiro, com `null` nos que não começaram. */
export function weeklyTotals(days) {
  const weeks = [];
  for (let start = 0; start < days.length; start += 7) {
    const counts = days.slice(start, start + 7).map((day) => day.count).filter((count) => count !== null);
    weeks.push(counts.length ? counts.reduce((sum, count) => sum + count, 0) : null);
  }
  return weeks;
}

export function longestStreak(days) {
  let longest = 0;
  let running = 0;
  for (const { count } of days) {
    running = count ? running + 1 : 0;
    longest = Math.max(longest, running);
  }
  return longest;
}

export function languageShares(repositories, ignored, limit = 5) {
  const sizes = new Map();
  for (const repository of repositories) {
    if (repository.name.toLowerCase() === ignored.toLowerCase()) continue;
    for (const { size, node } of repository.languages.edges) sizes.set(node.name, (sizes.get(node.name) ?? 0) + size);
  }
  const total = [...sizes.values()].reduce((sum, size) => sum + size, 0);
  return [...sizes]
    .sort((a, b) => b[1] - a[1])
    .slice(0, limit)
    .map(([name, size]) => ({ name, share: size / total }));
}

/** Resumo pronto para desenhar. */
export function summarize(profile, { year, today }, login) {
  const collection = profile.contributionsCollection;
  const calendar = collection.contributionCalendar;
  const counts = new Map(
    calendar.weeks.flatMap((week) => week.contributionDays).map((day) => [day.date, day.contributionCount]),
  );
  const days = fullYear(year, today, counts);
  const elapsed = days.filter((day) => day.count !== null);
  const total = calendar.totalContributions;

  return {
    year,
    today,
    total,
    days,
    weeks: weeklyTotals(days),
    breakdown: [
      { label: 'Commits públicos', value: collection.totalCommitContributions },
      { label: 'Pull requests', value: collection.totalPullRequestContributions },
      { label: 'Issues', value: collection.totalIssueContributions },
      { label: 'Revisões de código', value: collection.totalPullRequestReviewContributions },
      { label: 'Repositórios criados', value: collection.totalRepositoryContributions },
      { label: 'Atividade privada', value: collection.restrictedContributionsCount },
    ].filter((item) => item.value > 0),
    activeDays: elapsed.filter((day) => day.count > 0).length,
    longest: longestStreak(elapsed),
    best: elapsed.reduce((best, day) => (day.count > best.count ? day : best), elapsed[0]),
    weekly: total / (elapsed.length / 7),
    languages: languageShares(profile.repositories.nodes, login),
  };
}
