<!-- Generated from private documentation source. Do not edit directly. Source SHA256: 04d91af4b464d30358180f3c099d407393f7448def9bef32f76dd09b9821faa4 -->

# Astry website

Static Astro landing page for Astry. Source lives in `app/`.

Install [mise](https://mise.jdx.dev/) and run `mise run setup` to install the pinned toolchain and frozen dependencies. Run `mise run dev` to start the local site at `http://127.0.0.1:4321`. `mise run stop` stops this checkout's session.

Run `mise run check` for type checks, the production build, metadata and accessibility assertions, artwork checks, performance budgets and dependency auditing. `mise run clean` removes generated site output.

For Vercel, import this repository with the repository root as the Root Directory. The committed `vercel.json` selects the install/build commands, publishes `app/dist`, and preserves the site's security headers. No environment variables are required. The canonical site URL remains `https://info.astry.app`; attach that domain when configuring Vercel.
