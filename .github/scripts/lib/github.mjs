// Leitura do perfil na API GraphQL do GitHub, em uma única consulta.

const ENDPOINT = 'https://api.github.com/graphql';
const TIMEOUT_MS = 15_000;
const ATTEMPTS = 3;

const QUERY = `
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      totalRepositoryContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      nodes {
        name
        languages(first: 20, orderBy: { field: SIZE, direction: DESC }) { edges { size node { name } } }
      }
    }
  }
}`;

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function request(body, token) {
  const response = await fetch(ENDPOINT, {
    method: 'POST',
    signal: AbortSignal.timeout(TIMEOUT_MS),
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json', 'User-Agent': 'profile-readme' },
    body: JSON.stringify(body),
  });
  if (!response.ok) throw new Error(`GraphQL respondeu HTTP ${response.status}`);
  const { data, errors } = await response.json();
  if (errors?.length) throw new Error(`GraphQL: ${errors.map((error) => error.message).join('; ')}`);
  if (!data?.user) throw new Error('GraphQL: perfil não encontrado');
  return data.user;
}

/** Busca o perfil no intervalo dado. Repete com espera crescente: é só leitura. */
export async function fetchProfile(login, { from, to }, token) {
  if (!token) throw new Error('GH_TOKEN ausente no ambiente');
  for (let attempt = 1; ; attempt += 1) {
    try {
      return await request({ query: QUERY, variables: { login, from, to } }, token);
    } catch (error) {
      if (attempt === ATTEMPTS) throw error;
      console.warn(`[aviso] tentativa ${attempt} falhou: ${error.message}`);
      await sleep(2 ** attempt * 1000 + Math.random() * 500);
    }
  }
}
