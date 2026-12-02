// Règles d'architecture du frontend, vérifiées par `npm run archi` (ou `just archi`).
// Complément côté lint : Biome interdit `fetch` / `XMLHttpRequest` hors de src/api (biome.json).

const TESTS = ['\\.test\\.tsx?$', '^src/test/'];

/** @type {import('dependency-cruiser').IConfiguration} */
module.exports = {
  forbidden: [
    {
      name: 'ui-passe-par-src-api',
      comment:
        'Les composants appellent les fonctions métier de src/api (items.ts…), jamais le client HTTP bas niveau.',
      severity: 'error',
      from: { path: '^src/', pathNot: '^src/api/' },
      to: { path: '^src/api/client\\.ts$' },
    },
    {
      name: 'client-http-uniquement-dans-src-api',
      comment: 'Toute bibliothèque HTTP est réservée à src/api.',
      severity: 'error',
      from: { path: '^src/', pathNot: '^src/api/' },
      to: {
        path: 'node_modules/(axios|ky|ofetch|redaxios|superagent|got|node-fetch|cross-fetch|isomorphic-fetch|undici)/',
      },
    },
    {
      name: 'api-independante-de-l-ui',
      comment: "src/api ne connaît pas l'interface : pas d'import de composants.",
      severity: 'error',
      from: { path: '^src/api/' },
      to: { path: '^src/(features|components|pages)/|^src/App\\.tsx$' },
    },
    {
      name: 'keycloak-js-confine-a-src-auth',
      comment: "L'authentification passe par src/auth (token, login, logout).",
      severity: 'error',
      from: { path: '^src/', pathNot: '^src/auth/' },
      to: { path: 'node_modules/keycloak-js/' },
    },
    {
      name: 'pas-de-cycle',
      severity: 'error',
      from: {},
      to: { circular: true },
    },
    {
      name: 'pas-de-module-introuvable',
      severity: 'error',
      from: {},
      to: { couldNotResolve: true },
    },
    {
      name: 'pas-d-orphelin',
      comment: 'Module importé par personne : code mort ?',
      severity: 'error',
      from: { orphan: true, pathNot: [...TESTS, '\\.d\\.ts$', '^src/main\\.tsx$'] },
      to: {},
    },
    {
      name: 'pas-de-devdependency-dans-le-code-livre',
      severity: 'error',
      from: { path: '^src/', pathNot: TESTS },
      to: { dependencyTypes: ['npm-dev'], dependencyTypesNot: ['type-only'] },
    },
  ],
  options: {
    doNotFollow: { path: 'node_modules' },
    // TypeScript 7 (natif) n'expose plus l'API JS dont dependency-cruiser a besoin : on parse avec
    // swc, qui voit aussi les `import type` (pas besoin de tsPreCompilationDeps, qui exigerait tsc).
    parser: 'swc',
    enhancedResolveOptions: {
      extensions: ['.ts', '.tsx', '.js', '.jsx', '.json'],
      exportsFields: ['exports'],
      conditionNames: ['import', 'require', 'node', 'default', 'types'],
      mainFields: ['module', 'main', 'types', 'typings'],
    },
  },
};
