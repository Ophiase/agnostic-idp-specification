# C# binding

`symbolon build <identity> --target csharp` writes `<Universe>Identity.cs`:
one static class per audience, .NET 8 or later, implicit usings on.

```csharp
using Symbolon.Library;

var roles = LoansApi.Expand(User.FindAll("roles").Select(claim => claim.Value));
if (!roles.Contains(LoansApi.Role.Librarian)) return Forbid();
```

- `LoansApi.Audience` is the value for `JwtBearerOptions.Audience`.
- ASP.NET Core maps `roles` to `ClaimTypes.Role` unless
  `MapInboundClaims = false`; set it, so the claim keeps its standard name.
