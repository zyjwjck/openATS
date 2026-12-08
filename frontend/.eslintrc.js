const EXCLUDED_PATHS = [
  '*.sh',
  'node_modules/',
  '*.md',
  '*.woff',
  '*.ttf',
  '.vscode/',
  '.idea/',
  'dist/',
  'public/',
  'docs/',
  '.husky/',
  '.local/',
  'bin/',
  'Dockerfile',
]

// 宽松规则分组：类型宽松、命名宽松、模板宽松
const LENIENT_RULES = {
  typeRules: [
    '@typescript-eslint/ban-ts-ignore',
    '@typescript-eslint/explicit-function-return-type',
    '@typescript-eslint/no-explicit-any',
    '@typescript-eslint/no-var-requires',
    '@typescript-eslint/no-empty-function',
    '@typescript-eslint/ban-ts-comment',
    '@typescript-eslint/ban-types',
    '@typescript-eslint/no-non-null-assertion',
    '@typescript-eslint/explicit-module-boundary-types',
    '@typescript-eslint/no-unused-vars',
    'no-use-before-define',
    '@typescript-eslint/no-use-before-define',
    'no-unused-vars',
    'space-before-function-paren',
  ],
  templateRules: [
    'vue/custom-event-name-casing',
    'vue/attributes-order',
    'vue/one-component-per-file',
    'vue/html-closing-bracket-newline',
    'vue/max-attributes-per-line',
    'vue/multiline-html-element-content-newline',
    'vue/singleline-html-element-content-newline',
    'vue/attribute-hyphenation',
    'vue/require-default-prop',
    'vue/require-explicit-emits',
    'vue/multi-word-component-names',
  ],
}

const TAGGED_RULES = {
  scriptSetupRule: 'vue/script-setup-uses-vars',
  selfClosingRule: [
    'vue/html-self-closing',
    {
      html: { void: 'always', normal: 'never', component: 'always' },
      svg: 'always',
      math: 'always',
    },
  ],
}

const relaxedRuleNames = [...LENIENT_RULES.typeRules, ...LENIENT_RULES.templateRules]

const projectLintRules = relaxedRuleNames.reduce(
  (result, name) => {
    result[name] = 'off'
    return result
  },
  Object.assign({}, TAGGED_RULES.scriptSetupRule, TAGGED_RULES.selfClosingRule)
)

const lintEnvironments = {
  es6: true,
  browser: true,
  node: true,
}

const sourceParseOptions = {
  ecmaFeatures: { jsx: true },
  ecmaVersion: 2020,
  sourceType: 'module',
  jsxPragma: 'React',
  parser: '@typescript-eslint/parser',
}

const lintPresets = [
  'plugin:vue/vue3-recommended',
  'plugin:@typescript-eslint/recommended',
  'plugin:prettier/recommended',
]

const eslintPreset = {
  root: true,
  ignorePatterns: EXCLUDED_PATHS,
  env: lintEnvironments,
  parser: 'vue-eslint-parser',
  parserOptions: sourceParseOptions,
  extends: lintPresets,
  rules: projectLintRules,
}

module.exports = eslintPreset