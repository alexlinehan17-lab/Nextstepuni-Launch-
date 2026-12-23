import eslint from '@eslint/js';
import tseslint from 'typescript-eslint';

export default tseslint.config(
  eslint.configs.recommended,
  ...tseslint.configs.recommended,
  {
    rules: {
      '@typescript-eslint/no-explicit-any': 'off',
      '@typescript-eslint/no-unused-vars': ['warn', { argsIgnorePattern: '^_', varsIgnorePattern: '^_' }],
      '@typescript-eslint/consistent-type-imports': ['warn', { prefer: 'type-imports', fixStyle: 'inline-type-imports' }],
      '@typescript-eslint/no-empty-function': 'off',
      '@typescript-eslint/no-empty-object-type': 'off',
      'no-empty': 'off',
      'prefer-const': 'warn',
      'no-console': 'off',
    },
  },
  {
    ignores: ['dist/**', 'node_modules/**', 'public/markbank-audit/**', 'public/assets/research/around-the-corner/piece.js', 'tmp/mb-audit/tools/**', 'ios/**', 'android/**', '*.config.*', 'scripts/**', '*.py', 'functions/lib/**', 'docs/**', 'design-references/**', 'tmp/pdfs/**', 'tmp/feedback-qa/**', 'components/kobra/**', 'components/account-ui-runtime.js', 'components/approved-ui-runtime.js', 'components/learning/module-input-otp.js', 'components/kobra-navigation-runtime.js', 'components/kobra-calendar-runtime.js', 'components/kobra-navigation-types/**', 'components/approved-ui-types/**'],
  }
);
