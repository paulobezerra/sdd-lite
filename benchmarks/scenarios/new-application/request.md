Build a link shortener in this repository with Next.js (App Router), React, and TypeScript, storing data in SQLite through `node:sqlite`. Add no other dependency. It runs with `npm run build` and then `PORT=<port> DB_PATH=<file> npm start`.
- `/login` has a form with the field `email`. It identifies the user by e-mail only, with no password and no message sent, starts a session, and goes to `/links`. An invalid e-mail stays on the form.
- `/links` has a form with the field `url` and lists only that user's links, each as `<tr data-code="CODE">` with the short path `/r/CODE`, the target, and `<td class="clicks">N</td>`. Without a session it redirects to `/login`.
- Only `http` and `https` URLs are accepted.
- `/r/CODE` is public, redirects to the target, and counts one click. An unknown code answers 404.
