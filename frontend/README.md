# HiDonor Frontend

Next.js 14 (App Router) + TypeScript + Tailwind + TanStack Query.

## Local run

```bash
npm install
cp .env.example .env.local
npm run dev
```

Open: http://localhost:3000

## Notes

- No secrets in the frontend. The backend communicates with OpenRouter.
- Auth tokens are stored client-side for this reference implementation. For stricter security in production,
  switch to httpOnly cookies + CSRF protection.
