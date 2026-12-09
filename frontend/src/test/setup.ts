// Exécuté avant chaque fichier de test (voir vite.config.ts > test.setupFiles).
import '@testing-library/jest-dom/vitest' // ajoute toBeInTheDocument(), toHaveTextContent()...
import { cleanup } from '@testing-library/react'
import { afterEach } from 'vitest'

// Démonte les composants rendus après chaque test, pour que les tests restent indépendants.
afterEach(() => {
  cleanup()
})
