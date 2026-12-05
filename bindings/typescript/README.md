# TypeScript binding

`symbolon build <identity> --target typescript` writes
`<universe>-identity.ts`: no dependency, ES2022 (`Object.hasOwn`).

```ts
import { LOANS_API, expandLoansApi, type LoansApiToken } from "./library-identity";

const token = payload as LoansApiToken;
const roles = expandLoansApi(token.roles);
if (!roles.has("librarian")) throw new Error("forbidden");
```

- The role type is a union of string literals: a role removed from the
  declaration is a compile error wherever it was named.
