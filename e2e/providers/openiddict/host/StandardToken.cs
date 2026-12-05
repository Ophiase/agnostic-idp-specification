using System.Collections.Immutable;
using System.Security.Claims;
using System.Text.Json;
using Microsoft.IdentityModel.JsonWebTokens;
using OpenIddict.Abstractions;
using static OpenIddict.Abstractions.OpenIddictConstants;

namespace Agnids.Host;

public sealed class StandardToken(Seed seed, IOpenIddictScopeManager scopes)
{
    public async Task<ClaimsPrincipal> ForMachineAsync(string clientId, ImmutableArray<string> requested)
    {
        var identity = await IdentityAsync(clientId, requested);
        var audience = identity.GetResources().Single();
        identity.AddClaim(Roles(seed.RolesOf(clientId, audience)));
        return Principal(identity);
    }

    public async Task<ClaimsPrincipal> ForUserAsync(DevUser user, ImmutableArray<string> requested)
    {
        var identity = await IdentityAsync(user.Username, requested);
        var audience = identity.GetResources().Single();
        var roles = seed.DefaultRolesOf(audience).Union(user.Roles.GetValueOrDefault(audience) ?? []);
        identity.AddClaim(Roles(roles));
        foreach (var (name, value) in user.Claims)
        {
            identity.SetClaim(name, value);
        }
        return Principal(identity);
    }

    public static ClaimsPrincipal Reissued(ClaimsPrincipal principal)
    {
        var identity = (ClaimsIdentity)principal.Identity!;
        var roles = identity.GetClaims("roles");
        identity.RemoveClaims("roles");
        identity.AddClaim(Roles(roles));
        return Principal(identity);
    }

    private async Task<ClaimsIdentity> IdentityAsync(string subject, ImmutableArray<string> requested)
    {
        var identity = new ClaimsIdentity("agnids", Claims.Name, Claims.Role);
        identity.SetClaim(Claims.Subject, subject);
        identity.SetScopes(requested);
        var resources = new List<string>();
        await foreach (var resource in scopes.ListResourcesAsync(requested))
        {
            resources.Add(resource);
        }
        identity.SetResources(resources);
        return identity;
    }

    private static Claim Roles(IEnumerable<string> roles) =>
        new("roles", JsonSerializer.Serialize(roles), JsonClaimValueTypes.JsonArray);

    private static ClaimsPrincipal Principal(ClaimsIdentity identity)
    {
        identity.SetDestinations(_ => [Destinations.AccessToken]);
        return new ClaimsPrincipal(identity);
    }
}
