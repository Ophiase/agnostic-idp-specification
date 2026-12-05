using System.Text.Json;
using OpenIddict.Abstractions;

namespace Agnids.Host;

public sealed record SeedScope(string Name, string DisplayName, string[] Resources);

public sealed record SeedApplication(
    string ClientId,
    string DisplayName,
    string ClientType,
    string[] Permissions,
    string[] Requirements,
    string[] RedirectUris,
    string[] PostLogoutRedirectUris);

public sealed record Seed(
    SeedScope[] Scopes,
    SeedApplication[] Applications,
    Dictionary<string, Dictionary<string, string[]>> ClientRoles,
    Dictionary<string, string[]> DefaultUserRoles)
{
    public static Seed Read(string path) =>
        JsonSerializer.Deserialize<Seed>(File.ReadAllText(path))
        ?? throw new InvalidDataException($"no seed in {path}");

    public string[] RolesOf(string clientId, string audience) =>
        ClientRoles.GetValueOrDefault(clientId)?.GetValueOrDefault(audience) ?? [];

    public string[] DefaultRolesOf(string audience) =>
        DefaultUserRoles.GetValueOrDefault(audience) ?? [];

    public async Task ImportAsync(
        IOpenIddictScopeManager scopes, IOpenIddictApplicationManager applications, string secret)
    {
        foreach (var scope in Scopes)
        {
            var descriptor = new OpenIddictScopeDescriptor { Name = scope.Name, DisplayName = scope.DisplayName };
            descriptor.Resources.UnionWith(scope.Resources);
            await scopes.CreateAsync(descriptor);
        }
        foreach (var application in Applications)
        {
            await applications.CreateAsync(Describe(application, secret));
        }
    }

    private static OpenIddictApplicationDescriptor Describe(SeedApplication application, string secret)
    {
        var descriptor = new OpenIddictApplicationDescriptor
        {
            ClientId = application.ClientId,
            DisplayName = application.DisplayName,
            ClientType = application.ClientType,
            ClientSecret = application.ClientType == "confidential" ? secret : null,
        };
        descriptor.Permissions.UnionWith(application.Permissions);
        descriptor.Requirements.UnionWith(application.Requirements);
        descriptor.RedirectUris.UnionWith(application.RedirectUris.Select(uri => new Uri(uri)));
        descriptor.PostLogoutRedirectUris.UnionWith(application.PostLogoutRedirectUris.Select(uri => new Uri(uri)));
        return descriptor;
    }
}
